// The shell normaliser (design D-5, DD-10, DD-21, DD-24, DD-25): a command text in, the simple commands a shell would
// run out, in order. A small tokenizer, then a walk over its tokens. It imports nothing of the engine and never throws:
// text it cannot read is read as far as it goes, and says so: `readCommand` reports whether the reading is complete (DD-24,
// DD-28 C-4), which it is not past MAX_DEPTH, past the bound on total work, or after an internal error. Accepted leaks
// (DD-29): an alias, a function, a script file, `source`, `su -c`, `find -exec`, `ssh`, `watch`, `trap`, `coproc`, shells
// of other families, and a command word or shell string built at run time.

/** One argument, dequoted. `dynamic`: part of it is built at run time (`$x`, `$( )`, backticks, a brace list). */
export type Word = { text: string; quoted: boolean; dynamic: boolean }

export type Command = {
  /** The binary first, without its path; wrappers, assignments and git's global options are gone. */
  words: Word[]
  /** The matching text (DD-21): a quote holding one word and no shell character as typed, any other quote blanked. */
  text: string
  /** The folder it runs in as typed (joined across `cd` and `git -C`); null where the call starts. */
  dir: string | null
  /** False when the folder is built at run time or cannot be told (`cd $D`, `cd -`, `--git-dir`). */
  dirKnown: boolean
  /** Assignments before the command and those of `env`, dequoted. */
  env: Record<string, string>
  /** The targets of its output redirections (`>`, `>>`, `>|`, `&>`, `&>>`, `<>`, `>&`), dequoted (D-8). A redirection on a shell string, an
   *  `eval` or a keyword rides on a command of its own, `:`, so it is never dropped. */
  writes: Word[]
}

/** How many `-c` strings, substitutions and heredocs deep the walk reads. */
const MAX_DEPTH = 8
/** The total work of one reading is at most this many bytes per byte of the text, and a fixed amount more (DD-28 C-4). */
const WORK_PER_BYTE = 20
const WORK_FLOOR = 10_000
/** A folder longer than this is no longer told (a chain of `cd` would otherwise carry its whole path on every command). */
const MAX_DIR = 1024

/** The simple commands of a text, and whether the reading reached all of them. */
export type ShellReading = { commands: Command[]; complete: boolean }
type Ctx = { out: Command[]; work: number; limit: number; complete: boolean }

type Heredoc = { delim: string; strip: boolean; expands: boolean; body: string }
type WordTok = { t: 'word'; text: string; match: string; quoted: boolean; dynamic: boolean; subs: string[] }
type Tok = WordTok | { t: 'op'; op: string } | { t: 'redir'; op: string; here?: Heredoc }
type Dir = { dir: string | null; known: boolean }

const OPS = ';&|()<>'
const isSpace = (c: string) => c === ' ' || c === '\t' || c === '\r'
const blank = (body: string) => (/^[^\s;&|()<>$`\\"']+$/.test(body) ? body : '""')

/** Whether the word `w` starts at `j` and is followed by a space or the end, at a place a command can start. */
function keywordAt(src: string, j: number, w: string): boolean {
  if (!src.startsWith(w, j) || !/^(?:[\s;&|()]|$)/.test(src.slice(j + w.length, j + w.length + 1))) return false
  let k = j - 1
  while (k >= 0 && (src[k] === ' ' || src[k] === '\t')) k--
  return k < 0 || ';&|(){\n'.includes(src[k]!)
}

/** Index of the `)` that closes the `(` at `open`, or the end of the text. Quotes, escapes and comments are skipped, and
 *  so is the `)` that ends a `case` pattern. */
function scanParen(src: string, open: number): number {
  let depth = 0
  const cases: number[] = [] // the depth each open `case` began at: a `)` at that depth ends a pattern
  for (let j = open; j < src.length; j++) {
    const c = src[j]!
    if (c === '\\') j++
    else if (c === "'") { const e = src.indexOf("'", j + 1); if (e < 0) return src.length; j = e }
    else if (c === '"') {
      for (j++; j < src.length && src[j] !== '"'; j++) if (src[j] === '\\') j++
    }
    else if (c === '#' && /[\s;&|(]/.test(src[j - 1] ?? ' ')) { const e = src.indexOf('\n', j); if (e < 0) return src.length; j = e }
    else if (c === '(') depth++
    else if (c === ')') { if (cases.at(-1) !== depth && --depth === 0) return j }
    else if (c === 'c' && keywordAt(src, j, 'case')) cases.push(depth)
    else if (c === 'e' && cases.length && keywordAt(src, j, 'esac')) cases.pop()
  }
  return src.length
}

/** Whether an unquoted word holds a brace list (`{a,b}`, `{1..3}`): one pass, so a long run after a `{` costs nothing more. */
function hasBraceList(text: string): boolean {
  let open = false, sep = false
  for (let i = 0; i < text.length; i++) {
    const c = text[i]!
    if (c === '{') { open = true; sep = false }
    else if (!open) continue
    else if (c === '}') { if (sep) return true; open = false }
    else if (/\s/.test(c)) open = false
    else if (c === ',' || (c === '.' && text[i + 1] === '.')) sep = true
  }
  return false
}

const ANSI_C: Record<string, string> = { n: '\n', t: '\t', r: '\r', a: '\x07', b: '\b', e: '\x1b', E: '\x1b', f: '\f', v: '\v', '\\': '\\', "'": "'", '"': '"', '?': '?' }
/** The text of `$'…'` once its escapes are read: `\155` and `\x6d` and `m` are `m`. */
function ansiC(raw: string): string {
  return raw.replace(/\\(?:([0-7]{1,3})|x([0-9a-fA-F]{1,2})|u([0-9a-fA-F]{1,4})|U([0-9a-fA-F]{1,8})|c(.)|(.))/gs,
    (m, oct?: string, hex?: string, u4?: string, u8?: string, ctl?: string, ch?: string) => {
      if (oct) return String.fromCharCode(parseInt(oct, 8) & 255)
      const code = hex ?? u4 ?? u8
      if (code) { const n = parseInt(code, 16); return n <= 0x10ffff ? String.fromCodePoint(n) : '' }
      if (ctl) return String.fromCharCode(ctl.charCodeAt(0) & 31)
      return ANSI_C[ch ?? ''] ?? m
    })
}

/** Index of the `}` that closes the `{` at `open`, or the end of the text. */
function scanBrace(src: string, open: number): number {
  let depth = 0
  for (let j = open; j < src.length; j++) {
    if (src[j] === '\\') j++
    else if (src[j] === '{') depth++
    else if (src[j] === '}' && --depth === 0) return j
  }
  return src.length
}

/** The end of a backtick substitution that starts at `open`, and its text. */
function scanTick(src: string, open: number): { end: number; sub: string } {
  let sub = ''
  for (let j = open + 1; j < src.length; j++) {
    const c = src[j]!
    if (c === '\\' && j + 1 < src.length) { if (src[j + 1] !== '`') sub += c; sub += src[++j]! }
    else if (c === '`') return { end: j, sub }
    else sub += c
  }
  return { end: src.length, sub }
}

/** The substitutions of a text where a shell would run them (double quotes, an unquoted heredoc). */
function substitutionsOf(body: string): string[] {
  const subs: string[] = []
  for (let j = 0; j < body.length; j++) {
    if (body[j] === '\\') j++
    else if (body[j] === '$' && body[j + 1] === '(' && body[j + 2] !== '(') { const e = scanParen(body, j + 1); subs.push(body.slice(j + 2, e)); j = e }
    else if (body[j] === '`') { const t = scanTick(body, j); subs.push(t.sub); j = t.end }
  }
  return subs
}

/** One word from `i`: quotes, escapes and substitutions read; it ends at a space or an operator character. */
function readWord(src: string, from: number): WordTok & { end: number } {
  let text = '', match = '', quoted = false, dynamic = false
  const subs: string[] = []
  let i = from
  while (i < src.length) {
    const c = src[i]!
    if (isSpace(c) || c === '\n' || OPS.includes(c)) break
    if (c === '\\') {
      if (src[i + 1] === '\n') { i += 2; continue }
      if (i + 1 < src.length) { text += src[i + 1]; match += src[i + 1]; i += 2 } else i++
    } else if (c === "'") {
      const e = src.indexOf("'", i + 1), body = src.slice(i + 1, e < 0 ? src.length : e)
      i = e < 0 ? src.length : e + 1
      quoted = true; text += body; match += blank(body)
    } else if (c === '"') {
      let body = '', j = i + 1
      while (j < src.length && src[j] !== '"') {
        const d = src[j]!
        if (d === '\\' && '$`"\\\n'.includes(src[j + 1] ?? 'x')) { if (src[j + 1] !== '\n') body += src[j + 1]; j += 2 }
        else if (d === '$' && src[j + 1] === '(') {
          const e = scanParen(src, j + 1)
          if (src[j + 2] !== '(') subs.push(src.slice(j + 2, e))
          body += src.slice(j, e + 1); j = e + 1; dynamic = true
        } else if (d === '`') {
          const t = scanTick(src, j); subs.push(t.sub); body += src.slice(j, t.end + 1); j = t.end + 1; dynamic = true
        } else {
          if (d === '$' && /[A-Za-z_{@*#?!$0-9-]/.test(src[j + 1] ?? '')) dynamic = true
          body += d; j++
        }
      }
      i = Math.min(j + 1, src.length)
      quoted = true; text += body; match += blank(body)
    } else if (c === '$' && src[i + 1] === '(') {
      const e = scanParen(src, i + 1), raw = src.slice(i, e + 1)
      if (src[i + 2] !== '(') subs.push(src.slice(i + 2, e))
      text += raw; match += raw; dynamic = true; i = e + 1
    } else if (c === '$' && src[i + 1] === '{') {
      const e = scanBrace(src, i + 1), raw = src.slice(i, e + 1)
      text += raw; match += raw; dynamic = true; i = e + 1
    } else if (c === '$' && src[i + 1] === "'") {
      let j = i + 2, raw = ''
      while (j < src.length && src[j] !== "'") { if (src[j] === '\\') { raw += src[j]!; j++ } raw += src[j] ?? ''; j++ }
      const body = ansiC(raw)
      quoted = true; text += body; match += blank(body); i = Math.min(j + 1, src.length)
    } else if (c === '$' && src[i + 1] === '"') {
      i++
    } else if (c === '`') {
      const t = scanTick(src, i), raw = src.slice(i, t.end + 1)
      subs.push(t.sub); text += raw; match += raw; dynamic = true; i = t.end + 1
    } else {
      if (c === '$' && /[A-Za-z_@*#?!$0-9-]/.test(src[i + 1] ?? '')) dynamic = true
      text += c; match += c; i++
    }
  }
  if (!quoted && hasBraceList(text)) dynamic = true
  return { t: 'word', text, match, quoted, dynamic, subs, end: i }
}

/** The lines of a heredoc body from `i`, up to its delimiter; the index after it. */
function readHeredoc(src: string, from: number, h: Heredoc): number {
  let i = from
  while (i < src.length) {
    const nl = src.indexOf('\n', i), line = src.slice(i, nl < 0 ? src.length : nl)
    i = nl < 0 ? src.length : nl + 1
    if ((h.strip ? line.replace(/^\t+/, '') : line).replace(/\r$/, '') === h.delim) return i
    h.body += `${line}\n`
  }
  return i
}

function tokenize(src: string): Tok[] {
  const out: Tok[] = []
  const pending: Heredoc[] = []
  let arith = false // inside `(( … ))`, where `<<` shifts and starts no heredoc
  let i = 0
  while (i < src.length) {
    const c = src[i]!
    if (c === '\\' && src[i + 1] === '\n') { i += 2; continue }
    if (isSpace(c)) { i++; continue }
    if (c === '\n') {
      out.push({ t: 'op', op: '\n' }); i++
      for (const h of pending) i = readHeredoc(src, i, h)
      pending.length = 0
      continue
    }
    if (c === '#') { while (i < src.length && src[i] !== '\n') i++; continue }
    if ((c === '<' || c === '>') && src[i + 1] === '(') { out.push({ t: 'op', op: '(' }); i += 2; continue }
    if (c === '<' || c === '>' || (c === '&' && src[i + 1] === '>')) {
      if (c === '<' && src[i + 1] === '<' && src[i + 2] !== '<' && !arith) {
        const strip = src[i + 2] === '-'
        i += strip ? 3 : 2
        while (isSpace(src[i] ?? 'x')) i++
        const w = readWord(src, i)
        const here: Heredoc = { delim: w.text, strip, expands: !w.quoted, body: '' }
        pending.push(here); out.push({ t: 'redir', op: '<<', here }); i = Math.max(w.end, i)
        continue
      }
      const m = /^(?:<<<|&>>|&>|>>|>&|>\||<&|<>|>|<)/.exec(src.slice(i, i + 3))!
      out.push({ t: 'redir', op: m[0] }); i += m[0].length
      continue
    }
    if (OPS.includes(c)) {
      if (c === '(' && src[i + 1] === '(') arith = true
      else if (c === ')') arith = false
      const two = src.slice(i, i + 2)
      const op = two === '&&' || two === '||' || two === '|&' ? two : c
      out.push({ t: 'op', op: op === '|&' ? '|' : op }); i += op.length
      continue
    }
    const w = readWord(src, i)
    const { end, ...tok } = w
    i = Math.max(end, i + 1)
    if (/^\d+$/.test(tok.text) && !tok.quoted && (src[end] === '<' || src[end] === '>')) continue // a file descriptor
    out.push(tok)
  }
  return out
}

// ---------------------------------------------------------------- wrappers

const ASSIGN = /^[A-Za-z_][A-Za-z0-9_]*\+?=/
const KEYWORDS = new Set(['do', 'then', 'else', 'elif', 'if', 'while', 'until', '!', '{', '}'])
const BRANCHES = new Set(['then', 'do', 'else', 'elif']) // what follows may not run
const ENDS = new Set(['done', 'fi', 'esac'])
const HEADS = new Set(['for', 'select', 'case', 'function'])
const SHELLS = new Set(['bash', 'sh', 'zsh', 'dash', 'ksh', 'ash'])
const base = (p: string) => (p.includes('/') ? p.slice(p.lastIndexOf('/') + 1) : p)

const joinDir = (d: Dir, p: WordTok): Dir => {
  if (p.dynamic || p.text.startsWith('~')) return { dir: d.dir, known: false } // `~` is the shell's to expand
  if (!p.text.startsWith('/') && !d.known) return d
  const dir = p.text.startsWith('/') || d.dir === null ? p.text : `${d.dir.replace(/\/+$/, '')}/${p.text}`
  return dir.length > MAX_DIR ? { dir: d.dir, known: false } : { dir, known: true }
}

type Opts = { arg?: string[]; chdir?: string[] }
/** Drops the options of a wrapper, those that take an argument as well; returns the rest and the folder it sets. */
function dropOptions(rest: WordTok[], dir: Dir, o: Opts): { rest: WordTok[]; dir: Dir } {
  let k = 0
  while (rest[k] && !rest[k]!.dynamic && rest[k]!.text.startsWith('-') && rest[k]!.text !== '-') {
    const w = rest[k]!.text
    if (w === '--') { k++; break }
    const long = w.startsWith('--'), eq = w.indexOf('=')
    const name = long ? (eq < 0 ? w : w.slice(0, eq)) : w.slice(0, 2)
    const attached = long ? eq >= 0 : w.length > 2
    const takes = (o.arg ?? []).includes(name) || (o.chdir ?? []).includes(name)
    if (takes && (o.chdir ?? []).includes(name)) {
      const v: WordTok | undefined = attached ? { ...rest[k]!, text: long ? w.slice(eq + 1) : w.slice(2) } : rest[k + 1]
      if (v) dir = joinDir(dir, v)
    }
    k += takes && !attached ? 2 : 1
  }
  return { rest: rest.slice(k), dir }
}

type Unwrapped = { words: WordTok[]; env: Record<string, string>; dir: Dir; script?: string; xargs?: boolean }
type Step = { rest: WordTok[]; dir: Dir; script?: string }

/** The value of an option among the words a wrapper's options used: `-c x`, `-cx`, `-qc x`, `--call=x`, `--call x`. */
function optionValue(used: WordTok[], names: string[]): string | undefined {
  for (let k = 0; k < used.length; k++) {
    const t = used[k]!.text
    for (const n of names) {
      if (t === n) return used[k + 1]?.text
      if (n.startsWith('--')) { if (t.startsWith(`${n}=`)) return t.slice(n.length + 1) }
      else if (t.startsWith('-') && !t.startsWith('--')) {
        if (t.startsWith(n)) return t.slice(2)
        if (t.endsWith(n[1]!)) return used[k + 1]?.text
      }
    }
  }
  return undefined
}

/** A package runner (`npx`, `bunx`, `pnpm dlx`, `npm exec`): its options off; `-c` runs a shell string. */
function runner(rest: WordTok[], dir: Dir): Step {
  const r = dropOptions(rest, dir, { arg: ['-p', '--package', '-c', '--call', '-w', '--workspace'] })
  const script = optionValue(rest.slice(0, rest.length - r.rest.length), ['-c', '--call'])
  return script === undefined ? r : { ...r, script }
}

/** `env -S 'string'` splits the string into the command it runs; what follows it is added to the end. */
function envStep(rest: WordTok[], dir: Dir): Step {
  const r = dropOptions(rest, dir, { arg: ['-u', '--unset', '-S', '--split-string'], chdir: ['-C', '--chdir'] })
  const s = optionValue(rest.slice(0, rest.length - r.rest.length), ['-S', '--split-string'])
  return s === undefined ? r : { ...r, script: [s, ...r.rest.map(x => x.text)].join(' ') }
}

/** `script -c 'cmd'` and `flock file -c 'cmd'` run a shell string; `script`'s `-c` may sit in a cluster (`-qc`). */
function commandString(ws: WordTok[]): string | undefined {
  const k = ws.findIndex((x, n) => n > 0 && (/^-[a-zA-Z]*c$/.test(x.text) || x.text === '--command'))
  return k > 0 ? ws[k + 1]?.text : ws.find(x => x.text.startsWith('--command='))?.text.slice(10)
}

const SETPRIV_ARG = ['--ruid', '--euid', '--reuid', '--rgid', '--egid', '--regid', '--groups', '--inh-caps', '--ambient-caps', '--bounding-set', '--securebits', '--pdeathsig',
  '--selinux-label', '--apparmor-profile']

/** Assignments and wrappers off the front, until the binary that runs. A script is set when the wrapper runs a shell string. */
function unwrap(words: WordTok[], start: Dir): Unwrapped | null {
  const env: Record<string, string> = {}
  let ws = words, dir = start, xargs = false
  for (let n = 0; n < 40; n++) {
    let a = 0
    while (ws[a] && ASSIGN.test(ws[a]!.text)) { const t = ws[a]!.text, k = t.indexOf('='); env[t.slice(0, k).replace(/\+$/, '')] = t.slice(k + 1); a++ }
    if (a) ws = ws.slice(a)
    const w = ws[0]
    if (!w) return null
    if (w.dynamic) break
    const name = base(w.text)
    let r: Step | null
    switch (name) {
      case 'env': r = envStep(ws.slice(1), dir); break
      case 'stdbuf': r = dropOptions(ws.slice(1), dir, { arg: ['-i', '-o', '-e', '--input', '--output', '--error'] }); break
      case 'unbuffer': r = dropOptions(ws.slice(1), dir, {}); break
      case 'setpriv': r = dropOptions(ws.slice(1), dir, { arg: SETPRIV_ARG }); break
      case 'chrt': { const o = dropOptions(ws.slice(1), dir, {}); r = { rest: o.rest.slice(1), dir: o.dir }; break } // the priority
      case 'taskset': {
        const o = dropOptions(ws.slice(1), dir, { arg: ['-c', '--cpu-list'] })
        const listed = ws.slice(1, ws.length - o.rest.length).some(x => x.text.startsWith('-c') || x.text.startsWith('--cpu-list'))
        r = listed ? o : { rest: o.rest.slice(1), dir: o.dir } // the mask
        break
      }
      case 'flock': {
        const o = dropOptions(ws.slice(1), dir, { arg: ['-w', '--wait', '--timeout', '-E', '--conflict-exit-code', '-c', '--command'] })
        const script = optionValue(ws.slice(1, ws.length - o.rest.length), ['-c', '--command']) ?? commandString(o.rest)
        r = script !== undefined ? { rest: [], dir: o.dir, script } : { rest: o.rest.slice(1), dir: o.dir } // the lock file
        break
      }
      case 'script': { const script = commandString(ws); r = script === undefined ? null : { rest: [], dir, script }; break }
      case 'command': {
        if (ws.slice(1).some(x => x.text === '-v' || x.text === '-V')) return null
        r = dropOptions(ws.slice(1), dir, {}); break
      }
      case 'exec': r = dropOptions(ws.slice(1), dir, { arg: ['-a'] }); break
      case 'builtin': case 'nohup': case 'setsid': r = dropOptions(ws.slice(1), dir, {}); break
      case 'time': r = dropOptions(ws.slice(1), dir, { arg: ['-f', '--format', '-o', '--output'] }); break
      case 'timeout': {
        r = dropOptions(ws.slice(1), dir, { arg: ['-k', '--kill-after', '-s', '--signal'] })
        r = { rest: r.rest.slice(1), dir: r.dir }; break
      }
      case 'nice': r = dropOptions(ws.slice(1), dir, { arg: ['-n', '--adjustment'] }); break
      case 'ionice': r = dropOptions(ws.slice(1), dir, { arg: ['-c', '-n', '-p', '-P', '-u', '--class', '--classdata'] }); break
      case 'xargs': xargs = true; r = dropOptions(ws.slice(1), dir, { arg: ['-I', '-n', '-P', '-L', '-d', '-E', '-s', '-a', '--max-args', '--max-procs', '--delimiter', '--arg-file', '--replace'] }); break
      case 'sudo': case 'doas': {
        const opts = dropOptions(ws.slice(1), dir, { arg: ['-u', '-g', '-h', '-p', '-C', '-r', '-t', '-T', '-U', '-R', '--user', '--group', '--host', '--prompt',
          '--close-from', '--role', '--type', '--command-timeout', '--other-user', '--chroot'], chdir: ['-D', '--chdir'] })
        const shell = ws.slice(1, ws.length - opts.rest.length).some(x => /^(?:-[a-zA-Z]*[si][a-zA-Z]*|--shell|--login)$/.test(x.text))
        if (shell && opts.rest.length) return { words: [], env, dir: opts.dir, script: opts.rest.map(x => x.text).join(' '), xargs }
        r = opts; break
      }
      case 'npx': case 'bunx': case 'pnpx': r = runner(ws.slice(1), dir); break
      case 'pnpm': case 'yarn': case 'npm': case 'bun': r = ['dlx', 'exec', 'x'].includes(ws[1]?.text ?? '') ? runner(ws.slice(2), dir) : null; break
      default: r = null
    }
    if (!r) break
    if (r.script !== undefined) return { words: [], env, dir: r.dir, script: r.script, xargs }
    ws = r.rest
    dir = r.dir
  }
  const w = ws[0]
  if (!w) return null
  return { words: [{ ...w, text: w.dynamic ? w.text : base(w.text), match: w.dynamic ? w.match : base(w.match) }, ...ws.slice(1)], env, dir, xargs }
}

const GIT_ARG = ['--namespace', '--super-prefix', '--config-env', '--attr-source', '--exec-path']

/** git's global options off the front, and the folder they set. */
function gitGlobals(ws: WordTok[], start: Dir): { words: WordTok[]; dir: Dir } {
  let dir = start, i = 1
  while (ws[i] && !ws[i]!.dynamic && ws[i]!.text.startsWith('-') && ws[i]!.text !== '--') {
    const t = ws[i]!.text, eq = t.indexOf('='), name = eq < 0 ? t : t.slice(0, eq)
    const val = (): WordTok | undefined => (eq >= 0 ? { ...ws[i]!, text: t.slice(eq + 1) } : ws[i + 1])
    if (name === '-C') { const v = ws[i + 1]; if (v) dir = joinDir(dir, v); i += 2 }
    else if (name === '-c') i += 2
    else if (name === '--work-tree') { const v = val(); if (v) dir = joinDir(dir, v); i += eq >= 0 ? 1 : 2 }
    else if (name === '--git-dir') { dir = { dir: dir.dir, known: false }; i += eq >= 0 ? 1 : 2 }
    else if (GIT_ARG.includes(name)) i += eq >= 0 || name === '--exec-path' ? 1 : 2
    else i++ // a flag: -p, --no-pager, --bare, --literal-pathspecs, ...
  }
  return { words: [ws[0]!, ...ws.slice(i)], dir }
}

/** The script a shell command runs: the `-c` string, the heredocs, or null when it runs a file or nothing is known. */
function shellScript(ws: WordTok[]): { script: string } | { bare: true } | null {
  let i = 1, c = false, s = false
  while (ws[i] && !ws[i]!.dynamic && /^[-+]/.test(ws[i]!.text) && ws[i]!.text !== '--') {
    const t = ws[i]!.text
    if (/^[-+][oO]$/.test(t) || t === '--rcfile' || t === '--init-file') { i += 2; continue }
    if (!t.startsWith('--') && t.slice(1).includes('c')) c = true
    if (!t.startsWith('--') && t.slice(1).includes('s')) s = true
    i++
  }
  if (ws[i]?.text === '--') i++
  if (c) return ws[i] ? { script: ws[i]!.text } : null
  return s || i >= ws.length ? { bare: true } : null // `-s` reads the script from stdin, whatever operands follow
}

// ---------------------------------------------------------------- the walk

type Cur = { words: WordTok[]; subs: string[]; heredocs: Heredoc[]; strings: string[]; writes: WordTok[] }
const fresh = (): Cur => ({ words: [], subs: [], heredocs: [], strings: [], writes: [] })
/** The redirections whose target is written (D-8). */
const WRITING = new Set(['>', '>>', '>|', '&>', '&>>', '<>', '>&'])

/** The words `echo` or `printf` prints, as text a shell may read: as typed, and with `\n` and `\t` and a printf format read. */
function printed(name: string, args: WordTok[]): string[] {
  const plain = args.filter(w => !w.text.startsWith('-')).map(w => w.text)
  const raw = plain.join(' ')
  const unescape = (s: string) => s.replace(/\\([nt\\])/g, (_, c: string) => (c === 'n' ? '\n' : c === 't' ? '\t' : '\\'))
  if (name === 'echo') return raw.includes('\\') ? [raw, unescape(raw)] : [raw]
  const [format = '', ...values] = plain
  let used = 0
  const fill = () => format.replace(/%(%|[a-zA-Z])/g, (_, k: string) => (k === '%' ? '%' : (values[used++] ?? '')))
  let out = fill()
  while (used < values.length && /%[a-zA-Z]/.test(format)) { const before = used; out += fill(); if (used === before) break } // printf reuses its format
  return [unescape(out)]
}

function walk(src: string, start: Dir, depth: number, ctx: Ctx): void {
  if (!src.trim()) return
  ctx.work += src.length
  if (depth > MAX_DEPTH || ctx.work > ctx.limit) { ctx.complete = false; return }
  const out = ctx.out
  const toks = tokenize(src)
  let dir = start
  const stack: Dir[] = []
  let cur = fresh()
  let pipe: string[] = [] // the texts an earlier stage of this pipeline hands on: heredocs, here-strings, echo
  let target: string | null = null // the redirection whose target word comes next
  let prevOp = '' // the operator before the command being read
  let ran: Dir | null = null // the folder before the `cd` that the last flush ran, for an operator that drops its effect
  let merge: Dir | null = null // where the line goes on once a `cd` that may not have run is past: not known

  const sub = (text: string) => walk(text, { ...dir }, depth + 1, ctx)

  let pushedOwn = false // whether the last flush pushed the command it read, which carries its own `writes`
  const flush = () => {
    const c = cur
    cur = fresh()
    const writes = c.writes.map(({ text, quoted, dynamic }) => ({ text, quoted, dynamic }))
    pushedOwn = false
    read(c, writes)
    if (writes.length && !pushedOwn) out.push({ words: [{ text: ':', quoted: false, dynamic: false }], text: ':', dir: dir.dir, dirKnown: dir.known, env: {}, writes })
  }
  const read = (c: Cur, writes: Word[]) => {
    for (const s of c.subs) sub(s)
    for (const h of c.heredocs) if (h.expands) for (const s of substitutionsOf(h.body)) sub(s)
    const own = [...c.heredocs.map(h => h.body), ...c.strings]
    let k = 0, conditional = prevOp === '&&' || prevOp === '||'
    while (c.words[k] && !c.words[k]!.quoted && !c.words[k]!.dynamic && KEYWORDS.has(c.words[k]!.text)) { if (BRANCHES.has(c.words[k]!.text)) conditional = true; k++ }
    const ws = k ? c.words.slice(k) : c.words
    const first = ws[0]
    if (!first || (!first.quoted && (HEADS.has(first.text) || (ENDS.has(first.text) && ws.length === 1)))) { for (const s of own) pipe.push(s); return }
    const u = unwrap(ws, dir)
    if (!u) return
    if (u.script !== undefined) { walk(u.script, { ...u.dir }, depth + 1, ctx); return }
    let { words, dir: at } = u
    if (u.xargs) at = { dir: at.dir, known: false } // xargs adds arguments, so what the command acts on is not known
    const name = words[0]!.dynamic ? '' : words[0]!.text
    if (name === 'eval') { walk(words.slice(1).map(w => w.text).join(' '), { ...at }, depth + 1, ctx); return }
    if (SHELLS.has(name)) {
      const s = shellScript(words)
      if (u.xargs) for (const b of pipe) walk(b, { ...at }, depth + 1, ctx) // what xargs hands a shell may be its script
      if (s && 'script' in s) { walk(s.script, { ...at }, depth + 1, ctx); return }
      if (s && own.length + pipe.length) { for (const b of [...pipe, ...own]) walk(b, { ...at }, depth + 1, ctx); return }
    }
    if (name === 'git') { const g = gitGlobals(words, at); words = g.words; at = g.dir }
    let after: Dir | null = null // a cd changes the folder of the commands that follow, not its own
    if (name === 'cd' || name === 'pushd' || name === 'popd') {
      const arg = words.slice(1).filter(w => !(w.text.startsWith('-') && w.text !== '-' && !w.dynamic))[0]
      after = name === 'popd' || !arg || arg.text === '-' ? { dir: dir.dir, known: false } : joinDir(dir, arg)
    }
    if (name === 'echo' || name === 'printf') for (const s of printed(name, words.slice(1))) own.push(s)
    for (const s of own) pipe.push(s)
    const env = u.env
    pushedOwn = true
    out.push({
      words: words.map(({ text, quoted, dynamic }) => ({ text, quoted, dynamic })),
      text: words.map(w => w.match).join(' '),
      dir: at.dir, dirKnown: at.known && !('GIT_DIR' in env) && !('GIT_WORK_TREE' in env), env, writes,
    })
    if (after) {
      ran = dir
      if (conditional) merge = { dir: after.dir, known: false }
      dir = after
    }
  }

  for (const t of toks) {
    if (t.t === 'word') {
      for (const s of t.subs) cur.subs.push(s)
      if (target) { if (target === '<<<') cur.strings.push(t.text); else if (WRITING.has(target)) cur.writes.push(t); target = null } else cur.words.push(t)
    } else if (t.t === 'redir') {
      if (t.here) cur.heredocs.push(t.here)
      else target = t.op
    } else {
      target = null
      flush()
      if (ran && (t.op === '|' || t.op === '&' || t.op === '||')) { // the rest runs where the `cd` did not take it: a subshell, or a failed `cd`
        dir = ran
        if (t.op === '||') merge = { dir: dir.dir, known: false }
      }
      ran = null
      if ((t.op === ';' || t.op === '\n') && merge) { dir = merge; merge = null }
      if (t.op !== '|') pipe = []
      if (t.op === '(') stack.push({ ...dir })
      else if (t.op === ')') { dir = stack.pop() ?? dir; merge = null }
      prevOp = t.op
    }
  }
  flush()
}

/** The simple commands of a text, in the order a shell runs them, and whether all of the text was read (DD-24, DD-28 C-4). */
export function readCommand(text: string): ShellReading {
  const ctx: Ctx = { out: [], work: 0, limit: 0, complete: true }
  try {
    const src = String(text)
    ctx.limit = WORK_PER_BYTE * src.length + WORK_FLOOR
    walk(src, { dir: null, known: true }, 0, ctx)
  } catch { ctx.complete = false } // total: what was read stays
  return { commands: ctx.out, complete: ctx.complete }
}

/** The simple commands of a text, in the order a shell runs them. */
export const normalise = (text: string): Command[] => readCommand(text).commands

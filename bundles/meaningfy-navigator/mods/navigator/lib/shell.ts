// The shell normaliser (design D-5, DD-10, DD-21, DD-24, DD-25): a command text in, the simple commands a shell would
// run out, in order. A small tokenizer, then a walk over its tokens. It imports nothing of the engine and never throws:
// text it cannot read is read as far as it goes. Accepted leaks: an alias, a function, a script file, `source`,
// `env -S`, `su -c`, `find -exec`, and nesting deeper than MAX_DEPTH.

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
}

/** How many `-c` strings, substitutions and heredocs deep the walk reads. */
const MAX_DEPTH = 8

type Heredoc = { delim: string; strip: boolean; expands: boolean; body: string }
type WordTok = { t: 'word'; text: string; match: string; quoted: boolean; dynamic: boolean; subs: string[] }
type Tok = WordTok | { t: 'op'; op: string } | { t: 'redir'; op: string; here?: Heredoc }
type Dir = { dir: string | null; known: boolean }

const OPS = ';&|()<>'
const isSpace = (c: string) => c === ' ' || c === '\t' || c === '\r'
const blank = (body: string) => (/^[^\s;&|()<>$`\\"']+$/.test(body) ? body : '""')

/** Index of the `)` that closes the `(` at `open`, or the end of the text. Quotes and escapes are skipped. */
function scanParen(src: string, open: number): number {
  let depth = 0
  for (let j = open; j < src.length; j++) {
    const c = src[j]!
    if (c === '\\') j++
    else if (c === "'") { const e = src.indexOf("'", j + 1); if (e < 0) return src.length; j = e }
    else if (c === '"') {
      for (j++; j < src.length && src[j] !== '"'; j++) if (src[j] === '\\') j++
    }
    else if (c === '(') depth++
    else if (c === ')' && --depth === 0) return j
  }
  return src.length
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
      let j = i + 2, body = ''
      while (j < src.length && src[j] !== "'") { if (src[j] === '\\') { body += src[j]!; j++ } body += src[j] ?? ''; j++ }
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
  if (!quoted && /\{[^{}\s]*(?:,|\.\.)[^{}\s]*\}/.test(text)) dynamic = true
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
      if (c === '<' && src[i + 1] === '<' && src[i + 2] !== '<') {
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
const ENDS = new Set(['done', 'fi', 'esac'])
const HEADS = new Set(['for', 'select', 'case', 'function'])
const SHELLS = new Set(['bash', 'sh', 'zsh', 'dash', 'ksh', 'ash'])
const base = (p: string) => (p.includes('/') ? p.slice(p.lastIndexOf('/') + 1) : p)

const joinDir = (d: Dir, p: WordTok): Dir => {
  if (p.dynamic) return { dir: d.dir, known: false }
  if (p.text.startsWith('/') || p.text.startsWith('~')) return { dir: p.text, known: true }
  return d.known ? { dir: d.dir === null ? p.text : `${d.dir.replace(/\/+$/, '')}/${p.text}`, known: true } : d
}

type Opts = { arg?: string[]; chdir?: string[] }
/** Drops the options of a wrapper, those that take an argument as well; returns the rest and the folder it sets. */
function dropOptions(rest: WordTok[], dir: Dir, o: Opts): { rest: WordTok[]; dir: Dir } {
  let r = rest
  while (r[0] && !r[0].dynamic && r[0].text.startsWith('-') && r[0].text !== '-') {
    const w = r[0].text
    if (w === '--') { r = r.slice(1); break }
    const long = w.startsWith('--'), eq = w.indexOf('=')
    const name = long ? (eq < 0 ? w : w.slice(0, eq)) : w.slice(0, 2)
    const attached = long ? eq >= 0 : w.length > 2
    const takes = (o.arg ?? []).includes(name) || (o.chdir ?? []).includes(name)
    if (takes && (o.chdir ?? []).includes(name)) {
      const v: WordTok | undefined = attached ? { ...r[0], text: long ? w.slice(eq + 1) : w.slice(2) } : r[1]
      if (v) dir = joinDir(dir, v)
    }
    r = r.slice(takes && !attached ? 2 : 1)
  }
  return { rest: r, dir }
}

type Unwrapped = { words: WordTok[]; env: Record<string, string>; dir: Dir; script?: string }

/** A package runner (`npx`, `bunx`, `pnpm dlx`, `npm exec`): its options off; `-c` runs a shell string. */
function runner(rest: WordTok[], dir: Dir): { rest: WordTok[]; dir: Dir; script?: string } {
  const r = dropOptions(rest, dir, { arg: ['-p', '--package', '-c', '--call', '-w', '--workspace'] })
  const used = rest.slice(0, rest.length - r.rest.length)
  const c = used.findIndex(x => x.text === '-c' || x.text === '--call')
  const eq = used.find(x => x.text.startsWith('--call='))
  const script = eq ? eq.text.slice(7) : c >= 0 ? used[c + 1]?.text : undefined
  return script === undefined ? r : { ...r, script }
}

/** Assignments and wrappers off the front, until the binary that runs. A script is set when the wrapper runs a shell string. */
function unwrap(words: WordTok[], start: Dir): Unwrapped | null {
  const env: Record<string, string> = {}
  let ws = words, dir = start
  for (let n = 0; n < 40; n++) {
    while (ws[0] && ASSIGN.test(ws[0].text)) { const t = ws[0].text, k = t.indexOf('='); env[t.slice(0, k).replace(/\+$/, '')] = t.slice(k + 1); ws = ws.slice(1) }
    const w = ws[0]
    if (!w) return null
    if (w.dynamic) break
    const name = base(w.text)
    let r: { rest: WordTok[]; dir: Dir; script?: string } | null
    switch (name) {
      case 'env': r = dropOptions(ws.slice(1), dir, { arg: ['-u', '--unset', '-S', '--split-string'], chdir: ['-C', '--chdir'] }); break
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
      case 'xargs': r = dropOptions(ws.slice(1), dir, { arg: ['-I', '-n', '-P', '-L', '-d', '-E', '-s', '-a', '--max-args', '--max-procs', '--delimiter', '--arg-file', '--replace'] }); break
      case 'sudo': case 'doas': {
        const opts = dropOptions(ws.slice(1), dir, { arg: ['-u', '-g', '-h', '-p', '-C', '-r', '-t', '-T', '-U', '-R', '--user', '--group', '--host', '--prompt',
          '--close-from', '--role', '--type', '--command-timeout', '--other-user', '--chroot'], chdir: ['-D', '--chdir'] })
        const shell = ws.slice(1, ws.length - opts.rest.length).some(x => /^(?:-[a-zA-Z]*[si][a-zA-Z]*|--shell|--login)$/.test(x.text))
        if (shell && opts.rest.length) return { words: [], env, dir: opts.dir, script: opts.rest.map(x => x.text).join(' ') }
        r = opts; break
      }
      case 'npx': case 'bunx': case 'pnpx': r = runner(ws.slice(1), dir); break
      case 'pnpm': case 'yarn': case 'npm': case 'bun': r = ['dlx', 'exec', 'x'].includes(ws[1]?.text ?? '') ? runner(ws.slice(2), dir) : null; break
      default: r = null
    }
    if (!r) break
    if (r.script !== undefined) return { words: [], env, dir: r.dir, script: r.script }
    ws = r.rest
    dir = r.dir
  }
  const w = ws[0]
  if (!w) return null
  return { words: [{ ...w, text: w.dynamic ? w.text : base(w.text), match: w.dynamic ? w.match : base(w.match) }, ...ws.slice(1)], env, dir }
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
  let i = 1, c = false
  while (ws[i] && !ws[i]!.dynamic && /^[-+]/.test(ws[i]!.text) && ws[i]!.text !== '--') {
    const t = ws[i]!.text
    if (/^[-+][oO]$/.test(t) || t === '--rcfile' || t === '--init-file') { i += 2; continue }
    if (!t.startsWith('--') && t.slice(1).includes('c')) c = true
    i++
  }
  if (ws[i]?.text === '--') i++
  if (c) return ws[i] ? { script: ws[i]!.text } : null
  return i >= ws.length ? { bare: true } : null
}

// ---------------------------------------------------------------- the walk

type Cur = { words: WordTok[]; subs: string[]; heredocs: Heredoc[]; strings: string[] }
const fresh = (): Cur => ({ words: [], subs: [], heredocs: [], strings: [] })

function walk(src: string, start: Dir, depth: number, out: Command[]): void {
  if (depth > MAX_DEPTH) return
  const toks = tokenize(src)
  let dir = start
  const stack: Dir[] = []
  let cur = fresh()
  let pipe: string[] = [] // the texts an earlier stage of this pipeline hands on: heredocs, here-strings, echo
  let target: string | null = null // the redirection whose target word comes next

  const sub = (text: string) => walk(text, { ...dir }, depth + 1, out)

  const flush = () => {
    const c = cur
    cur = fresh()
    for (const s of c.subs) sub(s)
    for (const h of c.heredocs) if (h.expands) for (const s of substitutionsOf(h.body)) sub(s)
    const own = [...c.heredocs.map(h => h.body), ...c.strings]
    let ws = c.words
    while (ws[0] && !ws[0].quoted && !ws[0].dynamic && KEYWORDS.has(ws[0].text)) ws = ws.slice(1)
    const first = ws[0]
    if (!first || (!first.quoted && (HEADS.has(first.text) || (ENDS.has(first.text) && ws.length === 1)))) { pipe.push(...own); return }
    const u = unwrap(ws, dir)
    if (!u) return
    if (u.script !== undefined) { walk(u.script, { ...u.dir }, depth + 1, out); return }
    let { words, dir: at } = u
    const name = words[0]!.dynamic ? '' : words[0]!.text
    if (name === 'eval') { walk(words.slice(1).map(w => w.text).join(' '), { ...at }, depth + 1, out); return }
    if (SHELLS.has(name)) {
      const s = shellScript(words)
      if (s && 'script' in s) { walk(s.script, { ...at }, depth + 1, out); return }
      if (s && own.length + pipe.length) { for (const b of [...pipe, ...own]) walk(b, { ...at }, depth + 1, out); return }
    }
    if (name === 'git') { const g = gitGlobals(words, at); words = g.words; at = g.dir }
    let after: Dir | null = null // a cd changes the folder of the commands that follow, not its own
    if (name === 'cd' || name === 'pushd' || name === 'popd') {
      const arg = words.slice(1).filter(w => !(w.text.startsWith('-') && w.text !== '-' && !w.dynamic))[0]
      after = name === 'popd' || !arg || arg.text === '-' ? { dir: dir.dir, known: false } : joinDir(dir, arg)
    }
    if (name === 'echo' || name === 'printf') own.push(words.slice(1).filter(w => !w.text.startsWith('-')).map(w => w.text).join(' '))
    pipe.push(...own)
    const env = u.env
    out.push({
      words: words.map(({ text, quoted, dynamic }) => ({ text, quoted, dynamic })),
      text: words.map(w => w.match).join(' '),
      dir: at.dir, dirKnown: at.known && !('GIT_DIR' in env) && !('GIT_WORK_TREE' in env), env,
    })
    if (after) dir = after
  }

  for (const t of toks) {
    if (t.t === 'word') {
      cur.subs.push(...t.subs)
      if (target) { if (target === '<<<') cur.strings.push(t.text); target = null } else cur.words.push(t)
    } else if (t.t === 'redir') {
      if (t.here) cur.heredocs.push(t.here)
      else target = t.op
    } else {
      target = null
      flush()
      if (t.op !== '|') pipe = []
      if (t.op === '(') stack.push({ ...dir })
      else if (t.op === ')') dir = stack.pop() ?? dir
    }
  }
  flush()
}

/** The simple commands of a text, in the order a shell runs them. */
export function normalise(text: string): Command[] {
  const out: Command[] = []
  try { walk(String(text), { dir: null, known: true }, 0, out) } catch { /* total: what was read stays */ }
  return out
}

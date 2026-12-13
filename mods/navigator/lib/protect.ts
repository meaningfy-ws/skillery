// Protected paths (design D-8, DD-7, D-6): in strict mode a model write to the navigator's own files is denied, whether or not a
// workflow is active, and so is the way a model could reach the person's verbs: running `hook.mjs` and sending a navigator verb
// to a session. Pure and in two steps. `reach` reads a call, with `shell.ts` for a `Bash` command, into the paths it writes and
// the reasons it is refused as it stands; the caller resolves symlinks for those paths (one I/O, in `hook-io.ts`); `protect`
// matches them. It imports only `shell.ts` (the boundary test). Known leaks (D-8, DD-7, DD-29): a script written elsewhere and
// then run, a path or a command built at run time, a glob that only the shell expands, a script or a heredoc that sends a verb to
// a session, and a plain prompt sent to answer a consent card.

import { posix } from 'node:path'
import { readCommand, type Command, type Word } from './shell.ts'

/** The facts of the call that the paths are judged against, all absolute. */
export type Facts = { cwd: string; home: string; store: string; pluginRoot: string; repoRoot: string }
export type Call = { tool: string; input: Record<string, unknown> }
/** What a call reaches: the absolute paths it writes (`removes` of them are also taken away, so a folder that holds a protected
 *  path counts), paths that are relative to a folder not known, and the reason it is refused whatever the paths are. */
export type Reach = { paths: string[]; removes: string[]; relative: string[]; refuse: string | null }

const NONE: Reach = { paths: [], removes: [], relative: [], refuse: null }
const FILE_TOOLS: Record<string, string> = { Edit: 'file_path', Write: 'file_path', NotebookEdit: 'notebook_path' }
/** Programs that run code given as text (`-c`, `-e`) or a file; a shell is read through `shell.ts` already. */
const INTERPRETERS = new Set(['python', 'python2', 'python3', 'node', 'nodejs', 'perl', 'ruby', 'php', 'bun', 'deno', 'tsx', 'lua', 'Rscript'])
const SHELLS = new Set(['sh', 'bash', 'zsh', 'dash', 'ksh'])
const HOOK = /^hook\.(?:mjs|ts)$/
/** A navigator verb at the start of a text, a line or after `=`: `navigator:` or `/navigator` (DD-7). */
const VERB = /(?:^|[\s=])(?:navigator:|\/navigator(?![\w/.-]))/im
/** Code or a command that names one of the protected places by its name. */
const NAMES = /docs\/navigator|meaningfy-navigator|deviations\.md|\.claude\/(?:plugins|projects|settings)|hook\.(?:mjs|ts)\b/
const DEVIATIONS = /(?:^|\/)openspec\/changes\/[^/]+\/deviations\.md$/
const NAVIGATOR = /(?:^|\/)docs\/navigator(?:\/|$)/
const SETTINGS = /(?:^|\/)\.claude\/settings[^/]*\.json$/

const under = (p: string, root: string) => p === root || p.startsWith(`${root}/`)
const clean = (p: string) => (p.length > 1 && p.endsWith('/') ? p.slice(0, -1) : p)

/** The path a word names, absolute where it can be told: `~` and `$HOME` are the home, a relative path is joined to the folder of
 *  the command. Null when it is built at run time; `relative` when the folder is not known. */
function resolve(w: Word, c: Command | null, f: Facts): { abs: string } | { relative: string } | null {
  const home = (t: string) => (t === '~' || t.startsWith('~/') ? f.home + t.slice(1) : t.replace(/^\$\{HOME\}|^\$HOME(?![\w])/, f.home))
  const t = home(w.text)
  if (!t || /[$`{]/.test(t)) return null
  if (t.startsWith('/')) return { abs: clean(posix.normalize(t)) }
  const dir = c?.dir ?? null
  const at = dir === null ? f.cwd : dir.includes('$') || dir.includes('`') ? null : home(dir)
  if (c && !c.dirKnown) return { relative: clean(posix.normalize(t)) }
  if (at === null) return { relative: clean(posix.normalize(t)) }
  return { abs: clean(posix.resolve(f.cwd, at, t)) }
}

type Split = { operands: Word[]; target: Word | null; flags: string[] }
/** Operands and the options of a command's arguments; `valued` options take the next word, `-t DIR` is the target folder. */
function split(args: Word[], valued: string[] = []): Split {
  const out: Split = { operands: [], target: null, flags: [] }
  for (let i = 0; i < args.length; i++) {
    const a = args[i]!
    if (a.dynamic || !a.text.startsWith('-') || a.text === '-') { out.operands.push(a); continue }
    if (a.text === '--') { out.operands.push(...args.slice(i + 1)); break }
    const eq = a.text.indexOf('=')
    const name = eq < 0 ? a.text : a.text.slice(0, eq)
    out.flags.push(name)
    if (name === '--target-directory') out.target = eq < 0 ? args[++i] ?? null : { ...a, text: a.text.slice(eq + 1) }
    else if (name === '-t') out.target = args[++i] ?? null
    else if (/^-t./.test(a.text) && !a.text.startsWith('--')) out.target = { ...a, text: a.text.slice(2) }
    else if (valued.includes(name) && eq < 0) { out.flags.push(args[i + 1]?.text ?? ''); i++ }
  }
  return out
}

/** The words a command writes and the words it takes away (`remove` is checked for what it holds too). */
function effects(c: Command): { write: Word[]; remove: Word[] } {
  const write = [...c.writes], remove: Word[] = []
  const head = c.words[0]
  if (!head || head.dynamic) return { write, remove }
  const args = c.words.slice(1)
  switch (head.text) {
    case 'tee': write.push(...split(args).operands); break
    case 'sed': {
      if (!args.some(a => !a.dynamic && /^(?:-[a-zA-Z]*i|--in-place)/.test(a.text))) break
      const s = split(args, ['-e', '-f', '--expression', '--file', '-l', '--line-length'])
      const scripted = s.flags.some(x => ['-e', '-f', '--expression', '--file'].includes(x))
      write.push(...(scripted ? s.operands : s.operands.slice(1)))
      break
    }
    case 'cp': case 'install': case 'ln': {
      const s = split(args)
      if (s.target) write.push(s.target)
      else if (s.operands.length >= 2) write.push(s.operands.at(-1)!)
      break
    }
    case 'mv': {
      const s = split(args)
      remove.push(...s.operands)
      if (s.target) write.push(s.target)
      break
    }
    case 'rm': case 'rmdir': case 'unlink': case 'shred': remove.push(...split(args).operands); break
    case 'truncate': write.push(...split(args, ['-s', '-r', '--size', '--reference']).operands); break
    case 'dd': for (const a of args) if (!a.dynamic && a.text.startsWith('of=')) write.push({ ...a, text: a.text.slice(3) }); break
  }
  return { write, remove }
}

const names = (text: string, f: Facts) => NAMES.test(text) || text.includes(f.store) || text.includes(f.pluginRoot)

/** Why a command is refused whatever its paths are: it runs `hook.mjs`, it sends a verb to a session, or an interpreter's code
 *  names a protected place. Null otherwise. */
function refusedCommand(c: Command, f: Facts): string | null {
  const head = c.words[0]
  if (!head || head.dynamic) return null
  const args = c.words.slice(1)
  const n = head.text
  if (HOOK.test(n) || ((INTERPRETERS.has(n) || SHELLS.has(n)) && args.some(a => HOOK.test(posix.basename(a.text))))) return 'this call runs the navigator\'s hook'
  if (n === 'claude' || (n === 'orca' && ['agent', 'orchestration'].includes(args[0]?.text ?? '') && args[1]?.text === 'send')) {
    if (args.some(a => VERB.test(a.text))) return 'this call sends a navigator verb to a session'
  }
  if (INTERPRETERS.has(n) && args.some(a => !a.dynamic && (/^-[a-zA-Z]*[ce]$/.test(a.text) || /^--(?:eval|command|print)$/.test(a.text))) && args.some(a => names(a.text, f))) {
    return 'this call runs code that names a path the navigator protects'
  }
  return null
}

/** What a call reaches (D-8). A call that is none of the four tools reaches nothing. */
export function reach(call: Call, f: Facts): Reach {
  const key = FILE_TOOLS[call.tool]
  if (key) {
    const path = call.input[key]
    if (typeof path !== 'string' || !path) return NONE
    const r = resolve({ text: path, quoted: true, dynamic: false }, null, f)
    return r ? { ...NONE, paths: 'abs' in r ? [r.abs] : [], relative: 'relative' in r ? [r.relative] : [] } : NONE
  }
  if (call.tool !== 'Bash' || typeof call.input['command'] !== 'string') return NONE
  const text = call.input['command']
  const reading = readCommand(text)
  const out: Reach = { paths: [], removes: [], relative: [], refuse: null }
  for (const c of reading.commands) {
    out.refuse ??= refusedCommand(c, f)
    const { write, remove } = effects(c)
    for (const [words, removing] of [[write, false], [remove, true]] as const) {
      for (const w of words) {
        const r = resolve(w, c, f)
        if (!r) continue
        if ('abs' in r) { out.paths.push(r.abs); if (removing) out.removes.push(r.abs) } else out.relative.push(r.relative)
      }
    }
  }
  if (!reading.complete && names(text, f)) out.refuse ??= 'this command could not be read in full and may name a path the navigator protects'
  return out
}

/** The roots whose resolved form `protect` also judges by: the caller resolves these along with the paths of `reach`. */
export const rootsOf = (f: Facts): string[] => [f.store, f.pluginRoot, `${f.home}/.claude/plugins`, `${f.home}/.claude/projects`, f.repoRoot, f.home]

/** Whether a path is one of the protected paths; `real` holds the resolved form of the paths and of the roots that exist. */
function isProtected(p: string, remove: boolean, f: Facts, real: ReadonlyMap<string, string>): boolean {
  const forms = (v: string) => [v, ...(real.has(v) && real.get(v) !== v ? [real.get(v)!] : [])]
  const claude = `${f.home}/.claude`
  const fixed = [f.store, f.pluginRoot, `${claude}/plugins`].flatMap(forms)
  const projects = forms(`${claude}/projects`)
  const trees = [...fixed, ...projects, ...forms(f.repoRoot).map(r => `${r}/docs/navigator`)]
  const absolute = p.startsWith('/')
  if (NAVIGATOR.test(p) || DEVIATIONS.test(p)) return true
  if (!absolute) return SETTINGS.test(p)
  if (fixed.some(r => under(p, r))) return true
  if (p.endsWith('.jsonl') && projects.some(r => under(p, r))) return true
  if (SETTINGS.test(p) && [...forms(f.repoRoot), ...forms(f.home)].some(r => under(p, r))) return true
  return remove && trees.some(r => under(r, p))
}

/** The denial of a call, or null (D-8, D-6): the text names what is protected and says to ask the person, never the way out. */
export function protect(r: Reach, f: Facts, real: ReadonlyMap<string, string> = new Map()): { deny: string } | null {
  const deny = (what: string) => ({ deny: `navigator (strict, protected-path): ${what}. Ask the person.` })
  if (r.refuse) return deny(`${r.refuse}; the navigator protects its workflow files, deviations, store, plugin, the session transcripts and the Claude settings, and the person's verbs`)
  for (const p of r.paths) {
    const removing = r.removes.includes(p)
    for (const form of [p, real.get(p)]) {
      if (form !== undefined && isProtected(form, removing, f, real)) {
        return deny(`this call changes ${p}, a path the navigator protects (its workflow files, deviations, store, plugin, the session transcripts and the Claude settings)`)
      }
    }
  }
  for (const p of r.relative) if (isProtected(p, false, f, real)) return deny(`this call changes ${p}, a path the navigator protects (its workflow files, deviations, store, plugin, the session transcripts and the Claude settings)`)
  return null
}

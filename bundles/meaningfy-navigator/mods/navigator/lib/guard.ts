// The guard (design D-5, D-6, DD-10, DD-11, DD-15, DD-24, INV-1). Pure: no git, no file, no clock. Two steps. `recognise`
// turns a tool call into the guarded actions it holds, each with the tree it acts on; `decide` allows an action only when
// every gate of the active workflow that guards it is ok at that tree or accepted there. A fact that is missing is never
// a pass. It reads the shell through `shell.ts` and imports none of the skillery-specific modules (the boundary test).
// Accepted leaks are those of the normaliser, and a command that names its target only at run time is judged by its
// tree being unknown, which no gate passes.

import { posix } from 'node:path'
import { runnerCommand, type Reading } from './gate-check.ts'
import { gateWarning, type Loaded } from './process-drift.ts'
import { normalise, readCommand, type Command, type Word } from './shell.ts'
import { decideArchive, decideCommit, decideSpawn, personText, WARN_TAIL, type Decision, type DenyOpts, type Warned } from './strict.ts'
import type { Gate, NavState, Phase, Warning, Workflow } from './state.ts'
import { isBuilding, isStrict, matchesText, workflowOf } from './workflow.ts'
export type GuardKind = 'ship' | 'merge' | 'publish' | 'archive'
export type Call = { tool: string; input: Record<string, unknown> }

/** What the hook reads of a folder: `git rev-parse` and the remote, nothing else (D-5). Null: not a repository. */
export type RepoFacts = {
  root: string
  common: string
  branch: string | null
  upstream: string | null
  defaultBranch: string | null
  defaultRef: string | null
  remote: string | null // owner/name
}
/** A failure to read must throw, so the hook fails closed; null only means "not a repository". */
export type RepoOf = (folder: string) => RepoFacts | null

/** The tree an action acts on, named so the hook can read its key: refs to resolve, or a pull request's head. */
export type TreeSpec =
  | { kind: 'none' }
  | { kind: 'ref'; refs: string[]; folder: string }
  | { kind: 'pr'; pr: number | null; branch: string | null; folder: string }
  | { kind: 'unknown'; why: string }

export type Action = {
  kind: GuardKind | 'commit' | 'spawn' | 'consent'
  folder: string
  tree: TreeSpec
  pr?: number
  what: string
  texts?: string[] // consent: the matching text of each command of the call
  model?: string // spawn
}

/** What the hook gathered for one action (DD-25). Every field has a default that denies. */
export type Facts = {
  tree: { key: string } | { why: string }
  gates: Record<string, Reading>
  files: Record<string, boolean>
  subagentSkills: Loaded[]
  spawn?: { overspawn: Warning | null; above: { asked: string; allowed: string } | null }
  pluginRoot: string
}

const ALLOW: Decision = { allow: true }
const MOVED = 'a command earlier in this call changes what it acts on'
const MOVERS = new Set(['commit', 'merge', 'rebase', 'cherry-pick', 'reset', 'revert', 'pull', 'checkout', 'switch', 'am', 'push', 'tag', 'update-ref', 'branch',
  'fetch', 'symbolic-ref', 'filter-branch'])
const VERSIONERS = new Set(['npm', 'yarn', 'pnpm', 'bun']) // `<tool> version` commits and tags
const SHIP_BRANCHES = ['main', 'master', 'develop']
const GUARDED: GuardKind[] = ['ship', 'merge', 'publish', 'archive']

// ---------------------------------------------------------------- recognise

type Place = { folder: string; known: boolean; facts: RepoFacts | null; governed: boolean }

const unknown = (why: string): TreeSpec => ({ kind: 'unknown', why })
const text = (w: Word | null | undefined) => w?.text ?? ''
/** Appends without spreading: a list of any length is safe (a spread of 100,000 words throws). */
const addAll = <T>(to: T[], xs: readonly T[]) => { for (const x of xs) to.push(x) }
/** The first word that is not an option, after the command's own: `openspec --no-color archive x` is `archive`. */
const subcommand = (c: Command) => { for (let i = 1; i < c.words.length; i++) if (!c.words[i]!.text.startsWith('-')) return c.words[i]!.text; return '' }
const isMover = (w0: string, w1: string, w2: string) => (w0 === 'git' && MOVERS.has(w1)) || (w0 === 'gh' && w1 === 'pr' && w2 === 'checkout') || (VERSIONERS.has(w0) && w1 === 'version')
/** A boolean option as `gh` reads it: bare or true is on; `=false`, `=0`, `=f` is off; a value that cannot be read is off, which guards more. */
const flagOn = (o: Opt | undefined) => !!o && (!o[1] || /^(?:1|t|T|true|TRUE|True)$/.test(o[1].text))
const isTag = (n: string) => n.startsWith('refs/tags/') || /^v\d[\w.+-]*$/.test(n)
const tagRef = (n: string) => (n.startsWith('refs/tags/') ? n : `refs/tags/${n}`)

/** `owner/name` from a slug, a URL or an ssh address; null when it is none of them. */
export function slugOf(s: string): string | null {
  const m = /([^/:\s@]+)\/([^/\s]+?)(?:\.git)?\/?$/.exec(s.replace(/^https?:\/\/[^/]+\//, '').replace(/^[^@\s]+@[^:\s]+:/, ''))
  return m ? `${m[1]}/${m[2]}` : null
}
const sameSlug = (a: string, b: string) => a.toLowerCase() === b.toLowerCase()
/** A repository other than the one the call starts in is not governed (D-5); a missing remote cannot tell, so it is. */
const governedSlug = (slug: string | null, facts: RepoFacts | null) => !slug || !facts?.remote || sameSlug(slug, facts.remote)

type Opt = [string, Word | null]
/** Options and positionals of a command; `valued` lists the options that take the next word (or the rest of a short cluster). */
function scan(args: Word[], valued: string[]): { pos: Word[]; opts: Opt[] } {
  const pos: Word[] = []
  const opts: Opt[] = []
  for (let i = 0; i < args.length; i++) {
    const w = args[i]!
    const t = w.text
    if (t === '--') { addAll(pos, args.slice(i + 1)); break }
    if (t.startsWith('--')) {
      const eq = t.indexOf('=')
      if (eq > 0) opts.push([t.slice(0, eq), { ...w, text: t.slice(eq + 1) }])
      else opts.push([t, valued.includes(t) ? (args[++i] ?? null) : null])
    } else if (t.startsWith('-') && t.length > 1) {
      const n = t.slice(0, 2), last = `-${t.at(-1)}`
      if (valued.includes(n)) opts.push([n, t.length > 2 ? { ...w, text: t.slice(2).replace(/^=/, '') } : (args[++i] ?? null)])
      else if (t.length > 2 && valued.includes(last)) opts.push([last, args[++i] ?? null]) // a cluster that ends in a valued option: `-vt dir`
      else opts.push([t, null])
    } else pos.push(w)
  }
  return { pos, opts }
}
const optOf = (opts: Opt[], ...names: string[]) => opts.filter(o => names.includes(o[0])).at(-1)
const hasOpt = (opts: Opt[], ...names: string[]) => opts.some(o => names.includes(o[0]))

const PR_VALUED = ['-R', '--repo', '-t', '--title', '-b', '--body', '-F', '--body-file', '-B', '--base', '-H', '--head', '-a', '--assignee', '-l', '--label',
  '-m', '--milestone', '-p', '--project', '-r', '--reviewer', '-T', '--template']
const MERGE_VALUED = ['-R', '--repo', '-t', '--subject', '-b', '--body', '-F', '--body-file', '-A', '--author-email', '--match-head-commit']
const READY_VALUED = ['-R', '--repo']
const RELEASE_VALUED = ['-R', '--repo', '-t', '--title', '-n', '--notes', '-F', '--notes-file', '--target', '--notes-start-tag', '--discussion-category']
const API_VALUED = ['-X', '--method', '-f', '-F', '--field', '--raw-field', '--input', '-H', '--header', '-q', '--jq', '-t', '--template', '--hostname', '--cache', '-p', '--preview']
const PUSH_VALUED = ['-o', '--push-option', '--receive-pack', '--exec', '--repo']

/** Where a command runs and whether this repository governs it. */
function placeOf(c: Command, start: string, repoOf: RepoOf, home: RepoFacts | null): Place {
  if (!c.dirKnown || c.env['GIT_DIR'] || c.env['GIT_WORK_TREE']) return { folder: start, known: false, facts: null, governed: true }
  const folder = c.dir === null ? start : posix.resolve(start, c.dir)
  if (folder === start) return { folder, known: true, facts: home, governed: true }
  const facts = repoOf(folder)
  // a folder that is no repository is not another repository: the `cd` into it may never have run, so it stays governed (DD-28 C-2)
  return { folder, known: true, facts, governed: !facts || !home || facts.common === home.common }
}

export function recognise(call: Call, start: string, repoOf: RepoOf): Action[] {
  const input = call.input ?? {}
  const str = (k: string) => (typeof input[k] === 'string' ? (input[k] as string) : undefined)
  const home = repoOf(start)
  const at = (folder: string, tree: TreeSpec, kind: Action['kind'], what: string): Action => ({ kind, folder, tree, what })

  if (call.tool === 'Agent' || call.tool === 'Task') {
    const model = str('model')
    return [{ ...at(start, { kind: 'none' }, 'spawn', call.tool), ...(model ? { model } : {}) }]
  }
  if (call.tool === 'Skill') {
    const tree: TreeSpec = home ? { kind: 'ref', refs: ['HEAD'], folder: start } : unknown('the repository cannot be read here')
    return /^(?:[\w.-]+:)?(?:openspec-archive-change|opsx:archive)$/.test(str('skill') ?? '') ? [at(start, tree, 'archive', str('skill')!)] : []
  }
  if (call.tool !== 'Bash') return mcpActions(call, start, str, home)
  const command = str('command')
  if (typeof command !== 'string') return []

  const out: Action[] = []
  // what the governed movers so far hold, kept as a summary so each command asks in constant time
  let anyMover = false, unknownMover = false
  const moverRepos = new Set<string>()
  const read = readCommand(command)
  for (const c of read.commands) {
    const pl = placeOf(c, start, repoOf, home)
    const moved = anyMover && (!pl.known || !pl.facts || unknownMover || moverRepos.has(pl.facts.common))
    const w0 = text(c.words[0])
    const w1 = text(c.words[1])
    const treeOf = (refs: string[]): TreeSpec => !pl.known ? unknown('the folder it runs in is built at run time')
      : !pl.facts ? unknown(`the repository at ${pl.folder} cannot be read`) : moved ? unknown(MOVED) : { kind: 'ref', refs, folder: pl.folder }
    const prTree = (pr: number | null, branch: string | null): TreeSpec => !pl.known ? unknown('the folder it runs in is built at run time')
      : !pl.facts ? unknown(`the repository at ${pl.folder} cannot be read`) : moved ? unknown(MOVED) : { kind: 'pr', pr, branch, folder: pl.folder }
    if (pl.governed) {
      if (w0 === 'git') {
        if (w1 === 'commit') out.push(at(pl.folder, { kind: 'none' }, 'commit', c.text))
        else if (w1 === 'push') addAll(out, pushActions(c, pl, treeOf, unknown))
        else if (w1 === 'mv') addAll(out, moveArchive(c, 2, pl, treeOf))
      } else if (w0 === 'gh') addAll(out, ghActions(c, pl, treeOf, prTree))
      else if (w0 === 'openspec' && subcommand(c) === 'archive') out.push(at(pl.folder, treeOf(['HEAD']), 'archive', c.text))
      else if (w0 === 'mv') addAll(out, moveArchive(c, 1, pl, treeOf))
    }
    if (pl.governed && isMover(w0, w1, text(c.words[2]))) {
      anyMover = true
      if (!pl.known || !pl.facts) unknownMover = true
      else moverRepos.add(pl.facts.common)
    }
  }
  // a reading that stopped (too deep, too much work, an error) may hide any of them (DD-24, DD-28 C-4)
  if (!read.complete) for (const kind of GUARDED) out.push(at(start, unknown('the command is too long or too deeply nested to be read'), kind, 'a command that could not be read'))
  return out
}

function moveArchive(c: Command, from: number, pl: Place, treeOf: (refs: string[]) => TreeSpec): Action[] {
  const { pos, opts } = scan(c.words.slice(from), ['-t', '--target-directory'])
  const dest = optOf(opts, '-t', '--target-directory')?.[1] ?? pos.at(-1)
  if (!dest) return []
  const archive = (tree: TreeSpec): Action[] => [{ kind: 'archive', folder: pl.folder, tree, what: c.text }]
  if (dest.dynamic) return archive(unknown('the destination is built at run time'))
  // the destination as the folder the command runs in sees it: after `cd`, `git -C`, `./` and `..`
  const path = posix.normalize(dest.text.startsWith('/') ? dest.text : posix.join(c.dir ?? '', dest.text))
  return /(^|\/)openspec\/changes\/archive(\/|$)/.test(path) ? archive(treeOf(['HEAD'])) : []
}

/** The branch a push name means: `HEAD` and `@` are the checked-out one; a ref is told from `refs/heads/` or `heads/`. */
function branchName(dst: string, facts: RepoFacts | null): string {
  return dst === 'HEAD' || dst === '@' ? (facts?.branch ?? '') : dst.replace(/^(?:refs\/)?heads\//, '')
}
const shipBranch = (n: string, facts: RepoFacts | null) => !!n && (SHIP_BRANCHES.includes(n) || n === facts?.defaultBranch)

function pushActions(c: Command, pl: Place, treeOf: (refs: string[]) => TreeSpec, unk: (why: string) => TreeSpec): Action[] {
  const args = c.words.slice(2)
  const pos: Word[] = []
  let repo: Word | null = null
  let dry = false, all = false, tags = false, del = false
  for (let i = 0; i < args.length; i++) {
    const w = args[i]!
    const t = w.text
    if (t === '--') { addAll(pos, args.slice(i + 1)); break }
    if (t.startsWith('--')) {
      const eq = t.indexOf('=')
      const name = eq > 0 ? t.slice(0, eq) : t
      const value = eq > 0 ? { ...w, text: t.slice(eq + 1) } : null
      if (name === '--dry-run') dry = true
      else if (name === '--all' || name === '--mirror' || name === '--branches') all = true
      else if (name === '--tags' || name === '--follow-tags') tags = true
      else if (name === '--delete') del = true
      else if (PUSH_VALUED.includes(name)) { const v = value ?? args[++i] ?? null; if (name === '--repo') repo = v }
    } else if (t.startsWith('-') && t.length > 1) {
      if (t === '-o') i++
      else if (/^-[a-zA-Z]*n/.test(t)) dry = true
      else if (/^-[a-zA-Z]*d/.test(t)) del = true
    } else pos.push(w)
  }
  if (dry) return []
  const remote = repo ?? pos[0] ?? null
  const refspecs = repo ? pos : pos.slice(1)
  if (remote) {
    const r = remote.text
    if (/^(?:\/|\.\.?\/|~|file:)/.test(r)) return []
    if (/^(?:https?:\/\/|[^@\s]+@[^:\s]+:)/.test(r) && !governedSlug(slugOf(r), pl.facts)) return []
  }
  const f = pl.facts
  const out: Action[] = []
  const act = (kind: 'ship' | 'publish', tree: TreeSpec) => out.push({ kind, folder: pl.folder, tree, what: c.text })
  if (remote?.dynamic) act('ship', unk('the remote is built at run time'))
  for (const spec of refspecs) {
    if (spec.dynamic) { act('ship', unk('the destination is built at run time')); continue }
    const raw = spec.text.replace(/^\+/, '')
    const colon = raw.indexOf(':')
    const src = colon < 0 ? raw : raw.slice(0, colon)
    const dst = colon < 0 ? raw : raw.slice(colon + 1)
    if (raw.includes('*')) { act(/^(?:refs\/)?tags\//.test(dst) ? 'publish' : 'ship', unk('a pattern names every ref it matches')); continue }
    // a repository that cannot be read has no default branch to tell, so any branch may be a ship branch
    const ship = !f || shipBranch(branchName(dst, f), f)
    if (del || (colon >= 0 && src === '')) {
      if (dst === '' && colon >= 0) act('ship', unk('every matching branch is pushed'))
      else if (isTag(dst)) act('publish', unk('a delete acts on no tree'))
      else if (ship) act('ship', unk('a delete acts on no tree'))
    } else if (isTag(dst)) act('publish', treeOf([src === dst || isTag(src) ? tagRef(dst) : src]))
    else if (ship) act('ship', treeOf([src]))
  }
  if (!refspecs.length && !del) {
    const upstream = f?.upstream?.replace(/^[^/]+\//, '') ?? ''
    if (!f || shipBranch(f.branch ?? '', f) || shipBranch(upstream, f)) act('ship', treeOf(['HEAD']))
  }
  if (all) act('ship', unk('every branch is pushed'))
  if (tags) act('publish', unk('every tag is pushed'))
  return out
}

function ghActions(c: Command, pl: Place, treeOf: (refs: string[]) => TreeSpec, prTree: (pr: number | null, branch: string | null) => TreeSpec): Action[] {
  const [, a, b] = c.words.map(text)
  const rest = (n: number) => c.words.slice(n)
  const slugFor = (opts: Opt[]) => {
    const v = optOf(opts, '-R', '--repo')?.[1]
    return v ? slugOf(v.text) : c.env['GH_REPO'] ? slugOf(c.env['GH_REPO']) : null
  }
  const mk = (kind: 'ship' | 'merge' | 'publish', tree: TreeSpec, pr?: number): Action =>
    ({ kind, folder: pl.folder, tree, what: c.text, ...(pr === undefined ? {} : { pr }) })
  const prAction = (kind: 'ship' | 'merge', opts: Opt[], target: Word | undefined): Action[] => {
    let slug = slugOf(optOf(opts, '-R', '--repo')?.[1]?.text ?? c.env['GH_REPO'] ?? '')
    let pr: number | null = null
    let branch: string | null = null
    if (target) {
      const url = /^https?:\/\/[^/]+\/([^/]+\/[^/]+)\/pull\/(\d+)/.exec(target.text)
      if (target.dynamic) return [mk(kind, { kind: 'unknown', why: 'the pull request is built at run time' })]
      if (url) { slug = url[1]!; pr = Number(url[2]) } else if (/^\d+$/.test(target.text)) pr = Number(target.text)
      else branch = target.text
    }
    if (!governedSlug(slug, pl.facts)) return []
    return [mk(kind, prTree(pr, branch), pr ?? undefined)]
  }
  if (a === 'pr' && b === 'create') {
    const { opts } = scan(rest(3), PR_VALUED)
    if (!governedSlug(slugFor(opts), pl.facts)) return []
    if (flagOn(optOf(opts, '--draft', '-d'))) return []
    const head = optOf(opts, '--head', '-H')?.[1]
    return [mk('ship', head && (head.dynamic || head.text.includes(':')) ? { kind: 'unknown', why: 'the head branch is on another fork or built at run time' }
      : treeOf([head?.text ?? 'HEAD']))]
  }
  if (a === 'pr' && b === 'ready') {
    const { pos, opts } = scan(rest(3), READY_VALUED)
    return flagOn(optOf(opts, '--undo')) ? [] : prAction('ship', opts, pos[0])
  }
  if (a === 'pr' && b === 'merge') {
    const { pos, opts } = scan(rest(3), MERGE_VALUED)
    return flagOn(optOf(opts, '--disable-auto')) ? [] : prAction('merge', opts, pos[0])
  }
  if (a === 'release' && b === 'create') {
    const { pos, opts } = scan(rest(3), RELEASE_VALUED)
    if (!governedSlug(slugFor(opts), pl.facts)) return []
    const tag = pos[0]
    if (!tag || tag.dynamic) return [mk('publish', { kind: 'unknown', why: 'the tag is not named, or built at run time' })]
    const target = optOf(opts, '--target')?.[1]
    return [mk('publish', releaseTree(tagRef(tag.text), target, pl))]
  }
  if (a === 'api') return apiActions(c, pl, rest(2), mk)
  return []
}

function releaseTree(tag: string, target: Word | null | undefined, pl: Place): TreeSpec {
  if (!pl.known) return unknown('the folder it runs in is built at run time')
  if (target?.dynamic) return unknown('the target is built at run time')
  const refs = [tag, ...(target ? [target.text] : []), ...(pl.facts?.defaultRef ? [pl.facts.defaultRef] : [])]
  return { kind: 'ref', refs, folder: pl.folder }
}

function apiActions(c: Command, pl: Place, args: Word[], mk: (kind: 'ship' | 'merge' | 'publish', tree: TreeSpec, pr?: number) => Action): Action[] {
  const { pos, opts } = scan(args, API_VALUED)
  const method = optOf(opts, '-X', '--method')?.[1]
  const fields = opts.filter(o => ['-f', '-F', '--field', '--raw-field'].includes(o[0])).flatMap(o => (o[1] ? [o[1]] : []))
  const implied = fields.length > 0 || hasOpt(opts, '--input')
  const verb = method ? method.text.toUpperCase() : implied ? 'POST' : 'GET'
  if (verb === 'GET' || verb === 'HEAD') return []
  const endpoint = pos[0]
  if (!endpoint) return []
  const nowhere = unknown('what it acts on is built at run time')
  if (endpoint.dynamic) { // a write to an endpoint built at run time: what it names is told from the text it has
    const lead = /^(?:https?:\/\/[^/]+\/)?\/?repos\/([\w.-]+\/[\w.-]+)\//.exec(endpoint.text)
    if (lead && !governedSlug(lead[1]!, pl.facts)) return []
    const named: ('merge' | 'publish')[] = [...(/merge|pull/.test(endpoint.text) ? ['merge' as const] : []), ...(/release/.test(endpoint.text) ? ['publish' as const] : [])]
    return (named.length ? named : ['merge' as const, 'publish' as const]).map(k => mk(k, nowhere))
  }
  if (/^\/?graphql\/?$/.test(endpoint.text)) {
    const all = args.map(w => w.text).join('\n')
    const opaque = hasOpt(opts, '--input') || fields.some(f => f.dynamic || /^[^=]*=@/.test(f.text)) // a query read from a file or a variable
    return [...(opaque || /mergePullRequest|enablePullRequestAutoMerge/.test(all) ? [mk('merge', nowhere)] : []),
      ...(opaque || /createRelease/.test(all) ? [mk('publish', nowhere)] : [])]
  }
  let path = endpoint.text.replace(/^https?:\/\/[^/]+\//, '').replace(/^\/+/, '').replace(/[?#].*$/, '').replace(/\/+$/, '')
  const slugHere = pl.facts?.remote ?? null
  if (slugHere) path = path.replace('{owner}/{repo}', slugHere)
  const m = /^repos\/([^/]+\/[^/]+)\/(.*)$/.exec(path)
  if (!m) return []
  if (!governedSlug(m[1]!, pl.facts)) return []
  const pull = /^pulls\/([^/]+)\/merge$/.exec(m[2]!)
  if (pull) {
    const n = /^\d+$/.test(pull[1]!) ? Number(pull[1]) : null
    return [mk('merge', endpoint.dynamic || n === null ? nowhere : { kind: 'pr', pr: n, branch: null, folder: pl.folder }, n ?? undefined)]
  }
  if (/^releases(\/[^/]+)?$/.test(m[2]!)) {
    const field = (name: string) => fields.find(w => w.text.startsWith(`${name}=`))
    const tag = field('tag_name')
    if (!tag || tag.dynamic) return [mk('publish', nowhere)]
    const target = field('target_commitish')
    return [mk('publish', releaseTree(tagRef(tag.text.slice('tag_name='.length)), target ? { ...target, text: target.text.slice('target_commitish='.length) } : null, pl))]
  }
  return []
}

/** A GitHub MCP server's merge and release tools: the same actions as `gh`, acting on the folder the call starts in. */
function mcpActions(call: Call, start: string, str: (k: string) => string | undefined, home: RepoFacts | null): Action[] {
  const input = call.input ?? {}
  const own = str('owner') && str('repo') ? `${str('owner')}/${str('repo')}` : null
  if (own && home?.remote && !sameSlug(own, home.remote)) return []
  if (/merge_pull_request/.test(call.tool)) {
    const n = [input['pull_number'], input['pullNumber'], input['number']].find(v => typeof v === 'number') as number | undefined
    return [{ kind: 'merge', folder: start, tree: { kind: 'pr', pr: n ?? null, branch: null, folder: start }, what: call.tool, ...(n === undefined ? {} : { pr: n }) }]
  }
  if (/create_release/.test(call.tool)) {
    const tag = str('tag_name')
    const target = str('target_commitish')
    const tree: TreeSpec = tag && home
      ? { kind: 'ref', refs: [tagRef(tag), ...(target ? [target] : []), ...(home.defaultRef ? [home.defaultRef] : [])], folder: start }
      : unknown('the tag is not named, or the repository cannot be read')
    return [{ kind: 'publish', folder: start, tree, what: call.tool }]
  }
  return []
}

/** The consent gates need the workflow, so they ask for their own action: the matching text of every command (DD-24). */
export function consentAction(call: Call): Action | null {
  const command = call.tool === 'Bash' ? call.input?.['command'] : undefined
  return typeof command === 'string'
    ? { kind: 'consent', folder: '', tree: { kind: 'none' }, what: command, texts: normalise(command).map(c => c.text) } : null
}

/** Cheap and over-wide: whether the hook must read git for this call, and the folders it names. No git, no state. */
export function needs(call: Call, start: string): { guarded: boolean; folders: string[] } {
  const input = call.input ?? {}
  if (call.tool === 'Agent' || call.tool === 'Task') return { guarded: true, folders: [start] }
  if (call.tool === 'Skill') return { guarded: /archive/.test(String(input['skill'] ?? '')), folders: [start] }
  if (call.tool !== 'Bash') return { guarded: /merge_pull_request|create_release/.test(call.tool), folders: [start] }
  const read = typeof input['command'] === 'string' ? readCommand(input['command']) : { commands: [], complete: true }
  const cmds = read.commands
  const folders = [start]
  for (const c of cmds) if (c.dirKnown && c.dir !== null) folders.push(posix.resolve(start, c.dir))
  const candidate = (c: Command) => {
    const [w0, w1] = [text(c.words[0]), text(c.words[1])]
    return w0 === 'gh' || w0 === 'mv' || (w0 === 'git' && ['commit', 'push', 'mv'].includes(w1)) || (w0 === 'openspec' && subcommand(c) === 'archive')
  }
  return { guarded: !read.complete || cmds.some(candidate), folders: [...new Set(folders)] }
}

// ---------------------------------------------------------------- decide

export type GuardedGate = { id: string; gate: Extract<Gate, { kind: 'check' | 'file' }>; phase: string; w: Workflow }

/** The gates of the active workflow that guard an action: what the hook must read before it decides (D-5). */
export function gatesGuarding(s: NavState, kind: GuardKind): GuardedGate[] {
  const w = workflowOf(s)
  if (!w || !isStrict(s)) return []
  const out: GuardedGate[] = []
  for (const [id, gate] of Object.entries(w.gates ?? {})) {
    if ((gate.kind === 'check' || gate.kind === 'file') && gate.guards?.includes(kind)) {
      out.push({ id, gate, phase: w.phases.find((p: Phase) => p.gates?.includes(id))?.id ?? s.phase ?? '', w })
    }
  }
  return out
}

const ruleId = (kind: GuardKind) => `navigator-strict-${kind}` as const
export const orcaTail = ' If it keeps failing, ask the person; they can type `/navigator`.'
const keysOf = (person: string) => person.split('\n').flatMap(l => /^navigator: accept (\S+) "/.exec(l)?.[1] ?? [])

function decideGates(s: NavState, action: Action, facts: Facts, o: DenyOpts): Decision {
  const kind = action.kind as GuardKind
  // DD-32: in a building workflow a ship or an archive is never blocked; the gates that fail are recorded instead
  const warn = isBuilding(s) && (kind === 'ship' || kind === 'archive')
  const ask = warn ? '' : ' Ask the person.'
  const gates = gatesGuarding(s, kind)
  const t = facts?.tree
  const key = t && 'key' in t && typeof t.key === 'string' && t.key ? t.key : null
  const why = t && 'why' in t ? t.why : 'no tree was read for it'
  const texts: string[] = []
  const keys: string[] = []
  const logged: string[] = [] // what deviations.md records: the accept keys, and the gates that could not be judged
  for (const { id, gate, phase, w } of gates) {
    const accept = key ? `process:gate:${phase}:${id}@${key}` : null
    const name = `${w.name}/${id}`
    if (gate.kind === 'file') {
      if (facts?.files?.[id] === true || (accept && s.accepted.includes(accept))) continue
      texts.push(`${name}: no non-empty file matches ${gate.glob}.${ask}`)
      if (accept) keys.push(accept)
      logged.push(accept ?? `process:gate:${phase}:${id}@unknown`)
      continue
    }
    const reading = facts?.gates?.[id]
    if (key && (reading?.state === 'ok' || s.accepted.includes(accept!))) continue
    if (!key) {
      texts.push(`${name} cannot be judged: ${why}. Run the action as its own command, naming what it acts on.`)
      logged.push(`process:gate:${phase}:${id}@unknown`)
      continue
    }
    const detail = reading?.detail || 'no result for this tree'
    texts.push(`${name} ${reading?.state === 'fail' ? 'failed' : 'has no passing result'} at this tree (${detail}).` +
      (gate.inline || typeof facts?.pluginRoot !== 'string' ? ask : ` Run \`${runnerCommand(facts.pluginRoot, w.name, id)}\`.`))
    keys.push(accept!)
    logged.push(accept!)
  }
  if (!texts.length) return ALLOW
  const head = `navigator (strict, ${ruleId(kind)}): ${texts.join(' ')}`
  if (warn) return { allow: true, warn: `${head} ${WARN_TAIL}`, keys: [...new Set(logged)] }
  return { deny: `${head}${o.orca ? orcaTail : ''}`, person: personText([...new Set(keys)], o.slash) }
}

function decideConsent(s: NavState, action: Action, o: DenyOpts): Decision {
  if (isBuilding(s)) return ALLOW // DD-32: consent asks the person while shaping or operating, never while building
  const w = workflowOf(s)!
  const warnings: Warning[] = []
  for (const p of w.phases) {
    for (const id of p.gates ?? []) {
      const g = w.gates?.[id]
      if (g?.kind !== 'consent') continue
      const n = (action.texts ?? []).filter(t => matchesText(g.before, t)).length
      if (n >= 2 || (n === 1 && !s.consent[id])) warnings.push(gateWarning(w, p, id))
    }
  }
  if (!warnings.length) return ALLOW
  const what = `navigator (strict, navigator-strict-consent): ${[...new Set(warnings.map(x => x.message))].join('; ')}. Ask the person.`
  return { deny: o.orca ? `${what.slice(0, -1)}; they can type \`/navigator\`` : what, person: personText([], o.slash) }
}

/** A denial wins and the denials join; else the warnings join with each key once (DD-32); else allow. */
function merge(ds: Decision[], o: DenyOpts): Decision {
  const denied = ds.filter((d): d is { deny: string; person: string } => 'deny' in d)
  if (denied.length === 1) return denied[0]!
  if (denied.length) return { deny: denied.map(d => d.deny).join('\n'), person: personText([...new Set(denied.flatMap(d => keysOf(d.person)))], o.slash) }
  const warned = ds.filter((d): d is Warned => 'warn' in d)
  if (warned.length < 2) return warned[0] ?? ALLOW
  return { allow: true, warn: warned.map(d => d.warn).join('\n'), keys: [...new Set(warned.flatMap(d => d.keys))] }
}

/** One action: allowed when every gate that guards it passes at its tree (INV-1); loose and no workflow allow it. A spawn
 *  is judged in every mode (DD-32). */
export function decide(s: NavState, action: Action, facts: Facts, o: DenyOpts = {}): Decision {
  if (action.kind === 'spawn') return decideSpawn(facts?.spawn?.overspawn ?? null, facts?.spawn?.above ?? null)
  if (!isStrict(s) || !workflowOf(s)) return ALLOW
  switch (action.kind) {
    case 'commit': return decideCommit(s, o, facts?.subagentSkills ?? [])
    case 'consent': return decideConsent(s, action, o)
    case 'archive': return merge([decideGates(s, action, facts, o), decideArchive(s, o)], o)
    default: return decideGates(s, action, facts, o)
  }
}

/** Every action of a call: the denials join, each accept line once, the line that drops to loose last. */
export function decideCall(s: NavState, actions: Action[], factsOf: (a: Action) => Facts, o: DenyOpts = {}): Decision {
  return merge(actions.map(a => decide(s, a, factsOf(a), o)), o)
}

// ---------------------------------------------------------------- role rules (DD-11)

export type RoleCall = { tool: string; input: Record<string, unknown>; commands: Command[]; agentId?: string; agentType?: string }
export type RoleVerdict = { verdict: 'allow' } | { verdict: 'warn'; text: string } | { verdict: 'deny'; text: string }
/** A role rule reads the call and an inventory it is given, and answers; it holds no state. */
export type RoleRule<I> = (call: RoleCall, inventory: I) => RoleVerdict
export type RoleAnswer = { verdict: 'allow' | 'warn' | 'deny'; deny: string[]; warn: string[]; notes: string[]; text: string }

// eslint-disable-next-line @typescript-eslint/no-explicit-any
export const ROLE_RULES: readonly RoleRule<any>[] = []

export function roleCall(call: Call, who: { agentId?: string; agentType?: string } = {}): RoleCall {
  const command = call.tool === 'Bash' ? call.input?.['command'] : undefined
  return { tool: call.tool, input: call.input ?? {}, commands: typeof command === 'string' ? normalise(command) : [],
    ...(who.agentId ? { agentId: who.agentId } : {}), ...(who.agentType ? { agentType: who.agentType } : {}) }
}

/** Every rule is asked. A deny wins over a warn and every text is kept; loose turns a deny into a warn. A rule that throws or
 *  answers badly is a note, and the others still count. */
export function askRoleRules<I>(rules: readonly RoleRule<I>[], call: RoleCall, inventory: I, strict: boolean): RoleAnswer {
  const deny: string[] = []
  const warn: string[] = []
  const notes: string[] = []
  rules.forEach((rule, i) => {
    let v: RoleVerdict
    try { v = rule(call, inventory) } catch (e) { notes.push(`role rule ${i} failed: ${e instanceof Error ? e.message : String(e)}`); return }
    if (v?.verdict === 'allow') return
    if ((v?.verdict === 'deny' || v?.verdict === 'warn') && typeof v.text === 'string') (v.verdict === 'deny' && strict ? deny : warn).push(v.text)
    else notes.push(`role rule ${i} answered badly`)
  })
  return { verdict: deny.length ? 'deny' : warn.length ? 'warn' : 'allow', deny, warn, notes, text: [...deny, ...warn].join('\n') }
}

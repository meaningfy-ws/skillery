// The hook adapter's I/O (design D-1, D-2, D-3, DD-15): files, git and processes. No decision is made here: `hook.ts`
// asks, `lib/` decides. Only `hook.ts`, the in-app module's `io.ts` (for the acts log and the last denial, DD-5, DD-6) and the runner
// (for the file port) import this file; `lib/` never does (R-0019).

import { execFile } from 'node:child_process'
import { appendFile, mkdir, open, readdir, readFile, realpath, rename, rm, stat, writeFile } from 'node:fs/promises'
import { basename, dirname, join } from 'node:path'
import { promisify } from 'node:util'
import { actLine, globBase, INLINE_LIMIT_MS } from './lib/adapter.ts'
import { cleanGitEnv, type Git } from './lib/gate-check.ts'
import type { RepoFacts } from './lib/guard.ts'
import { slugOf } from './lib/guard.ts'
import type { FileRead, RoleInput } from './lib/role-rules.ts'
import type { FsPort } from './lib/repo-reads.ts'
import { parseRevParse } from './lib/root.ts'
import type { Root } from './lib/state.ts'
import { subagentSkills, type Act } from './lib/transcript.ts'
import { globRegex } from './lib/workflow.ts'

const exec = promisify(execFile)
const GIT_MS = 4000
const GH_MS = 8000

/** node's file system as the port the shared reads take (DD-30 F-6). */
export const nodeFs: FsPort = {
  exists: p => stat(p).then(() => true, () => false),
  list: async dir => Promise.all((await readdir(dir)).map(async name => {
    const s = await stat(join(dir, name)).catch(() => null)
    return { name, kind: s?.isDirectory() ? 'dir' : s?.isFile() ? 'file' : 'other', mtimeMs: s?.mtimeMs ?? 0 }
  })),
  read: p => readFile(p, 'utf8'),
}

// ---------------------------------------------------------------- git and gh

/** A git function bound to a folder, for `treeKey` and the guard: the hook's own repository variables are dropped. */
export const gitIn = (cwd: string): Git => (args, env) =>
  exec('git', args, { cwd, env: { ...cleanGitEnv(process.env), ...env }, timeout: GIT_MS, maxBuffer: 1 << 26 }).then(r => r.stdout)

/** Standard output of a git call, or null when it fails. */
export const gitOut = (cwd: string, args: string[]) => gitIn(cwd)(args).then(s => s.trim(), () => null)

/** The working tree `dir` belongs to, with its branch now; null outside a repository. */
export async function rootAt(dir: string): Promise<Root | null> {
  const out = await gitOut(dir, ['rev-parse', '--show-toplevel', '--git-common-dir', '--abbrev-ref', 'HEAD'])
  return out === null ? null : parseRevParse(out, dir)
}

/** What the guard reads of a folder (D-5); null when it is no repository. A fact that cannot be read is null, never a guess. */
export async function repoFacts(folder: string): Promise<RepoFacts | null> {
  const root = await rootAt(folder)
  if (!root) return null
  const [upstream, head, url] = await Promise.all([
    gitOut(folder, ['rev-parse', '--abbrev-ref', '--symbolic-full-name', '@{u}']),
    gitOut(folder, ['symbolic-ref', '--short', 'refs/remotes/origin/HEAD']),
    gitOut(folder, ['remote', 'get-url', 'origin']),
  ])
  return { root: root.path, common: root.common, branch: root.branch === 'HEAD' ? null : root.branch, upstream: upstream || null,
    defaultBranch: head ? head.replace(/^origin\//, '') : null, defaultRef: head || null, remote: url ? slugOf(url) : null }
}

/** `gh` in a folder: its output, or why it failed. */
export async function gh(cwd: string, args: string[]): Promise<{ ok: true; out: string } | { ok: false; why: string }> {
  try {
    return { ok: true, out: (await exec('gh', args, { cwd, env: cleanGitEnv(process.env), timeout: GH_MS, maxBuffer: 1 << 24 })).stdout }
  } catch (e) {
    const err = e as { stderr?: string; message?: string }
    return { ok: false, why: (err.stderr || err.message || 'gh failed').trim().slice(0, 200) }
  }
}

/** An inline check gate, run live (D-3): `sh -c` in the repository, killed after the limit; never from the cache. */
export function runInline(cwd: string, run: string): Promise<{ code: number | null; output: string; timedOut: boolean }> {
  return new Promise(resolve => {
    execFile('sh', ['-c', run], { cwd, env: cleanGitEnv(process.env), timeout: INLINE_LIMIT_MS, killSignal: 'SIGKILL', maxBuffer: 1 << 20 }, (error, stdout, stderr) => {
      const e = error as (NodeJS.ErrnoException & { killed?: boolean; code?: number | string }) | null
      const timedOut = !!e?.killed
      resolve({ code: e === null ? 0 : typeof e.code === 'number' ? e.code : null, output: `${stdout}${stderr}`, timedOut })
    })
  })
}

// ---------------------------------------------------------------- the store (D-2)

export const storeOf = (common: string) => join(common, 'meaningfy-navigator')

/** The file as text, or null when it is not there or cannot be read. */
export const readText = (path: string) => readFile(path, 'utf8').then(t => t, () => null)

/** One line added to the end of a log (the acts log, D-4); the folder is made. */
export async function appendLine(path: string, line: string): Promise<void> {
  await mkdir(dirname(path), { recursive: true })
  await appendFile(path, line.endsWith('\n') ? line : `${line}\n`)
}

/** One act in the session's acts log (D-4): the one writer, for the hook (3.3) and for the in-app module's `mode` and `accept` verbs (DD-6). */
export const appendAct = (store: string, sessionId: string, at: number, signal: Act['signal']) =>
  appendLine(join(store, 'acts', `${sessionId}.jsonl`), actLine(at, signal))

/** The session's last denial as `hook.ts` kept it, for `/navigator` (DD-5); null when there is none. */
export const readDenial = (store: string, sessionId: string) => readText(join(store, 'denials', `${sessionId}.json`))

/** Written by rename, so a reader never sees half of it. */
export async function writeAtomic(path: string, text: string): Promise<void> {
  await mkdir(dirname(path), { recursive: true })
  const temp = `${path}.${process.pid}.${Date.now()}.tmp`
  try {
    await writeFile(temp, text)
    await rename(temp, path)
  } catch (e) {
    await rm(temp, { force: true }).catch(() => {})
    throw e
  }
}

export const remove = (path: string) => rm(path, { force: true }).catch(() => {})

// ---------------------------------------------------------------- the spawn ledger (DD-42)

/** A spawn the hook let through in the lead's current turn; the transcript may not hold its call yet, nor a parallel one's. */
export type SpawnEntry = { toolUseId: string; type: string; description: string; agentId?: string }

const spawnDir = (store: string, sessionId: string) => join(store, 'spawns', sessionId)
const spawnFile = (store: string, sessionId: string, toolUseId: string) => join(spawnDir(store, sessionId), encodeURIComponent(toolUseId))

/** Claims the spawn in the session's ledger: created exclusively, so a second claim of the same id changes nothing. A store that
 *  cannot be written loses the entry, never the call. */
export async function claimSpawn(store: string, sessionId: string, entry: SpawnEntry): Promise<void> {
  try {
    await mkdir(spawnDir(store, sessionId), { recursive: true })
    await writeFile(spawnFile(store, sessionId, entry.toolUseId), JSON.stringify(entry), { flag: 'wx' })
  } catch { /* exists, or the store is not writable */ }
}

/** The spawns the session's ledger holds; an entry that cannot be read or is not one is left out. */
export async function readSpawns(store: string, sessionId: string): Promise<SpawnEntry[]> {
  const dir = spawnDir(store, sessionId)
  const names = await readdir(dir).catch(() => [] as string[])
  const out: SpawnEntry[] = []
  for (const name of names.sort()) {
    try {
      const e = JSON.parse(await readFile(join(dir, name), 'utf8'))
      if (e && typeof e.toolUseId === 'string' && typeof e.type === 'string' && typeof e.description === 'string') {
        out.push({ toolUseId: e.toolUseId, type: e.type, description: e.description, ...(typeof e.agentId === 'string' ? { agentId: e.agentId } : {}) })
      }
    } catch { /* half-written or not JSON */ }
  }
  return out
}

/** A refused spawn does not count: its entry goes. */
export const releaseSpawn = (store: string, sessionId: string, toolUseId: string) => remove(spawnFile(store, sessionId, toolUseId))

/** The lead's turn ended: the ledger of the turn goes. */
export const clearSpawns = (store: string, sessionId: string) => rm(spawnDir(store, sessionId), { recursive: true, force: true }).catch(() => {})

/** Each absolute path with its symlinks resolved (D-8): where it does not exist yet, the nearest folder that does, with the rest
 *  of the path joined to it. Only a path that differs from its real form is in the map. */
export async function realPaths(paths: string[]): Promise<Map<string, string>> {
  const out = new Map<string, string>()
  const real = async (p: string): Promise<string> => {
    try { return await realpath(p) } catch { /* not there: its folder */ }
    const up = dirname(p)
    return up === p ? p : join(await real(up), basename(p))
  }
  await Promise.all([...new Set(paths)].map(async p => { const r = await real(p); if (r !== p) out.set(p, r) }))
  return out
}

// ---------------------------------------------------------------- the transcript (D-2)

/** The file's identity and size, or null when it is not there. */
export const statFile = (path: string) => stat(path).then(s => ({ inode: s.ino, size: s.size }), () => null)

/** The bytes of `path` from `offset` to the end. */
export async function readFrom(path: string, offset: number): Promise<Uint8Array> {
  const handle = await open(path, 'r')
  try {
    const size = (await handle.stat()).size
    const buf = Buffer.alloc(Math.max(0, size - offset))
    let got = 0
    while (got < buf.length) {
      const { bytesRead } = await handle.read(buf, got, buf.length - got, offset + got)
      if (bytesRead === 0) break
      got += bytesRead
    }
    return buf.subarray(0, got)
  } finally {
    await handle.close()
  }
}

/** What the session's subagents loaded: the `Skill` uses of `<session>/subagents/*.jsonl` (T-3). */
export async function readSubagentSkills(dir: string): Promise<{ name: string; at: number }[]> {
  const names = (await readdir(dir).catch(() => [])).filter(n => n.endsWith('.jsonl'))
  return (await Promise.all(names.map(async n => subagentSkills(await readFile(join(dir, n)).catch(() => new Uint8Array()))))).flat()
}

// ---------------------------------------------------------------- the repository (D-3, D-5)

/** The guardrails thresholds, unparsed: installed in `data/`, else in the host skill of this source repository. */
export async function readThresholds(pluginRoot: string): Promise<unknown> {
  for (const p of [`${pluginRoot}/data/session-thresholds.json`, `${pluginRoot}/skills/guardrails/assets/session-thresholds.json`]) {
    const text = await readText(p)
    if (text !== null) { try { return JSON.parse(text) } catch { return null } }
  }
  return null
}

/** The role inventory (DD-11) from the plugin root when it is there, else empty. */
export async function readInventory(pluginRoot: string): Promise<unknown> {
  const text = await readText(`${pluginRoot}/skills/guardrails/assets/role-inventory.json`)
  try { return text === null ? {} : JSON.parse(text) } catch { return {} }
}

/** One inventory file (D-2): parsed, unreadable or unparsable with a short reason (no path), or `null` when there is none. */
async function readJsonFile(path: string): Promise<FileRead> {
  let text: string
  try { text = await readFile(path, 'utf8') }
  catch (e) {
    const code = (e as NodeJS.ErrnoException)?.code
    return code === 'ENOENT' || code === 'ENOTDIR' ? null : { ok: false, reason: `cannot be read (${code ?? 'error'})` }
  }
  try { return { ok: true, value: JSON.parse(text) } }
  catch { return { ok: false, reason: 'is not valid JSON' } }
}

/** The inventories the role rules receive (D-2): the shipped one (`data/`, else this repository's host skill) and the repository's. Never throws. */
export async function readRoleInput(pluginRoot: string, repoRoot: string | null): Promise<RoleInput> {
  const shipped = (await readJsonFile(`${pluginRoot}/data/role-inventory.json`))
    ?? await readJsonFile(`${pluginRoot}/skills/guardrails/assets/role-inventory.json`)
  const repo = repoRoot === null ? null : await readJsonFile(`${repoRoot}/docs/navigator/role-inventory.json`)
  return { shipped, repo }
}

/** Whether a non-empty file matches `glob` under `root` (a guarding `file` gate, D-5). Bounded: 5,000 entries. */
export async function globHolds(root: string, glob: string): Promise<boolean> {
  const nonEmpty = (p: string) => stat(p).then(s => s.isFile() && s.size > 0, () => false)
  const base = globBase(glob)
  if (base === glob) return nonEmpty(join(root, glob))
  const re = globRegex(glob)
  let budget = 5000
  const walk = async (rel: string): Promise<boolean> => {
    for (const e of await readdir(join(root, rel), { withFileTypes: true }).catch(() => [])) {
      if (--budget < 0) return false
      const p = rel ? `${rel}/${e.name}` : e.name
      if (e.isDirectory()) { if (e.name !== '.git' && e.name !== 'node_modules' && await walk(p)) return true }
      else if (re.test(p) && await nonEmpty(join(root, p))) return true
    }
    return false
  }
  return walk(base)
}

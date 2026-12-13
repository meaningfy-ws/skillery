// The repository reads every adapter makes the same way (DD-30 F-6): the workflow files, the followed change, the
// default workflows. The in-app module reads through `$.fs`, the runner and the hook adapter through node's, so the
// file system comes in as a port and the logic is written once.

import { appetitesOf, archivedFolders, readChange, type ChangeFiles } from './change.ts'
import { ARCHIVE_DIR } from './deviations.ts'
import { planHash } from './plan-hash.ts'
import { relativeTo } from './root.ts'
import type { Root, Signal, Workflow } from './state.ts'
import { resolveWorkflows, type Source } from './workflow.ts'

export type Entry = { name: string; kind: string; mtimeMs?: number }
export type FsPort = {
  exists(path: string): Promise<boolean>
  list(dir: string): Promise<Entry[]>
  read(path: string): Promise<string>
}

/** The `*.workflow.json` files of a folder, by name; a missing folder has none. */
export async function workflowSources(fs: FsPort, dir: string): Promise<Source[]> {
  if (!(await fs.exists(dir))) return []
  const names = (await fs.list(dir)).map(f => f.name).filter(n => n.endsWith('.workflow.json')).sort()
  return Promise.all(names.map(async n => ({ path: `${dir}/${n}`, text: await fs.read(`${dir}/${n}`) })))
}

/** Defaults: `<plugin root>/data/workflows` when installed, else the host skills' assets in this source repository. */
export async function defaultSources(fs: FsPort, pluginRoot: string): Promise<Source[]> {
  const installed = await workflowSources(fs, `${pluginRoot}/data/workflows`)
  if (installed.length) return installed
  if (!(await fs.exists(`${pluginRoot}/skills`))) return []
  const skills = (await fs.list(`${pluginRoot}/skills`)).filter(e => e.kind === 'dir').map(e => e.name).sort()
  return (await Promise.all(skills.map(s => workflowSources(fs, `${pluginRoot}/skills/${s}/assets/workflows`)))).flat()
}

/** Defaults, then the followed root's `docs/navigator` on top (design §4.3). */
export async function workflowsSignal(fs: FsPort, o: { id: string; root: string | null; pluginRoot: string; at: number }): Promise<Signal> {
  const repo = o.root ? (await workflowSources(fs, `${o.root}/docs/navigator`)).map(f => ({ ...f, path: relativeTo(o.root, f.path) })) : []
  return { kind: 'WorkflowsRead', id: o.id, ...resolveWorkflows(await defaultSources(fs, o.pluginRoot), repo), at: o.at }
}

/** One change folder (`proposal.md` required) as the files readChange takes; its `id` is the folder name. */
async function changeFolder(fs: FsPort, dir: string, name: string): Promise<ChangeFiles | null> {
  const files = await fs.list(`${dir}/${name}`)
  const has = (n: string) => files.find(f => f.name === n)
  if (!has('proposal.md')) return null
  return {
    id: name,
    proposal: await fs.read(`${dir}/${name}/proposal.md`),
    tasks: has('tasks.md') ? await fs.read(`${dir}/${name}/tasks.md`) : null,
    design: !!has('design.md'),
    // Ticking a box is not a PLAN change: only design.md stales a skill gate (DD-38, D-15).
    planHash: planHash(has('design.md') ? await fs.read(`${dir}/${name}/design.md`) : null),
    designMtime: has('design.md')?.mtimeMs ?? 0, // the hash says whether it changed, the mtime when (D-29)
  }
}

async function changeFolders(fs: FsPort, dir: string, keep: (names: string[]) => string[]): Promise<ChangeFiles[]> {
  if (!(await fs.exists(dir))) return []
  const names = keep((await fs.list(dir)).filter(d => d.kind === 'dir').map(d => d.name))
  return (await Promise.all(names.map(n => changeFolder(fs, dir, n)))).filter((c): c is ChangeFiles => c !== null)
}

/** The change the branch follows (design §6.1). Outside a repository there is none (error matrix). */
export async function changeSignal(fs: FsPort, o: { id: string; root: Root | null; lastChangeId: string | null; workflows: Workflow[]; at: number }): Promise<Signal> {
  if (!o.root) return { kind: 'ChangeRead', id: o.id, change: null, openChanges: 0, at: o.at }
  const dir = `${o.root.path}/openspec/changes`
  const open = await changeFolders(fs, dir, ns => ns.filter(n => n !== ARCHIVE_DIR))
  const archived = await changeFolders(fs, `${dir}/${ARCHIVE_DIR}`, ns => archivedFolders(ns, o.lastChangeId))
  // The epic-delivery workflow names the appetites (design §6.1); the mod holds no list.
  const appetites = appetitesOf(o.workflows.find(w => w.activate.openChange) ?? null)
  return { kind: 'ChangeRead', id: o.id, ...readChange(open, archived, o.lastChangeId, o.root.branch, appetites), at: o.at }
}

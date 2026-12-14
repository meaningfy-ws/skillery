// repo-reads.ts: the repository reads the in-app module, the runner and the hook adapter share (DD-30 F-6), over a file
// port. Success: workflow files, the followed change and the default workflows read the same from any port. Failure: a
// missing folder throws, a bad file is dropped silently, the archive folder is read as a change.

import { test } from 'node:test'
import assert from 'node:assert/strict'
import { changeSignal, defaultSources, workflowSources, workflowsSignal, type FsPort } from './repo-reads.ts'

const WF = (name: string, mode?: string) => JSON.stringify({ name, title: name, owner: 'x', ...(mode ? { mode } : {}), activate: { openChange: true },
  phases: [{ id: 'p', owner: 'x', expect: [], enter: {} }] })

/** A port over a map of path → text; a folder exists when a path lies under it. */
function memory(files: Record<string, string>): FsPort {
  const names = Object.keys(files)
  const under = (dir: string) => names.filter(n => n.startsWith(`${dir}/`)).map(n => n.slice(dir.length + 1))
  return {
    exists: async p => p in files || under(p).length > 0,
    list: async dir => [...new Set(under(dir).map(n => n.split('/')[0]!))].sort()
      .map(name => ({ name, kind: `${dir}/${name}` in files ? 'file' : 'dir', mtimeMs: 7 })),
    read: async p => { if (!(p in files)) throw new Error(`ENOENT ${p}`); return files[p]! },
  }
}

test('workflowSources reads only *.workflow.json, sorted, and a missing folder is empty', async () => {
  const fs = memory({ '/d/b.workflow.json': WF('b'), '/d/a.workflow.json': WF('a'), '/d/notes.md': 'x' })
  assert.deepEqual((await workflowSources(fs, '/d')).map(s => s.path), ['/d/a.workflow.json', '/d/b.workflow.json'])
  assert.deepEqual(await workflowSources(fs, '/nope'), [])
})

test('defaultSources: the installed data/workflows, else the host skills\' assets', async () => {
  const installed = memory({ '/p/data/workflows/i.workflow.json': WF('i'), '/p/skills/s/assets/workflows/s.workflow.json': WF('s') })
  assert.deepEqual((await defaultSources(installed, '/p')).map(s => s.path), ['/p/data/workflows/i.workflow.json'])
  const source = memory({ '/p/skills/z/assets/workflows/z.workflow.json': WF('z'), '/p/skills/a/assets/workflows/a.workflow.json': WF('a') })
  assert.deepEqual((await defaultSources(source, '/p')).map(s => s.path), ['/p/skills/a/assets/workflows/a.workflow.json', '/p/skills/z/assets/workflows/z.workflow.json'])
})

test('workflowsSignal: repo files override, paths are relative to the root, the mode follows D-39', async () => {
  const fs = memory({ '/p/data/workflows/d.workflow.json': WF('d'), '/r/docs/navigator/d.workflow.json': WF('d', 'strict') })
  const s = await workflowsSignal(fs, { id: 'w1', root: '/r', pluginRoot: '/p', at: 5 })
  assert.equal(s.kind, 'WorkflowsRead')
  if (s.kind !== 'WorkflowsRead') return
  assert.equal(s.mode, 'strict')
  assert.equal(s.workflows[0]!.source, 'docs/navigator/d.workflow.json')
  assert.equal(s.at, 5)
  const none = await workflowsSignal(fs, { id: 'w2', root: null, pluginRoot: '/p', at: 5 })
  assert.equal(none.kind === 'WorkflowsRead' && none.mode, 'loose')
})

test('changeSignal: no root is no change; an open change is read with its tasks; the archive folder is not a change', async () => {
  const fs = memory({
    '/r/openspec/changes/feat/proposal.md': '## Appetite\n\nSMALL\n', '/r/openspec/changes/feat/tasks.md': '## 1. A\n- [x] 1.1 a\n- [ ] 1.2 b\n',
    '/r/openspec/changes/feat/design.md': '# d', '/r/openspec/changes/archive/2026-01-01-old/proposal.md': 'x',
  })
  const none = await changeSignal(fs, { id: 'c0', root: null, lastChangeId: null, workflows: [], at: 1 })
  assert.deepEqual(none, { kind: 'ChangeRead', id: 'c0', change: null, openChanges: 0, at: 1 })
  const s = await changeSignal(fs, { id: 'c1', root: { path: '/r', common: '/r/.git', branch: 'feature/feat' }, lastChangeId: null, workflows: [], at: 2 })
  assert.equal(s.kind === 'ChangeRead' && s.change?.id, 'feat')
  assert.equal(s.kind === 'ChangeRead' && s.change?.done, 1)
  assert.equal(s.kind === 'ChangeRead' && s.openChanges, 1)
})

// The tree key (design D-3): the one gate-check function that touches the file system. It lives beside the adapters, not in
// `lib/`, because the in-app module reaches `lib/gate-check.ts` and the engine refuses a module that imports `node:` files.

import { copyFile, rm, stat, utimes } from 'node:fs/promises'
import { dirname, join } from 'node:path'
import { randomUUID } from 'node:crypto'
import type { Git } from './lib/gate-check.ts'

/** `openspec/changes/<one folder>/handover.md`, from the top of the repository whatever the folder git runs in (Q-14). */
const HANDOVER = ':(top,glob)openspec/changes/*/handover.md'

/** The git tree of the tracked content, without hand-over notes: of the worktree (a copy of the index after
 *  `git add -u`) or of a commit. Committing exactly the content checked gives the same key. The user's index and
 *  files are never touched: git works on a temporary index in the same git folder. */
export async function treeKey(git: Git, at: { commit: string } | null = null): Promise<string> {
  const index = (await git(['rev-parse', '--path-format=absolute', '--git-path', 'index'])).trim()
  const temp = join(dirname(index), `navigator-key-${process.pid}-${randomUUID()}`)
  const env = { GIT_INDEX_FILE: temp }
  try {
    if (at) {
      // A ref is a name here, even one that starts with a dash.
      const tree = (await git(['rev-parse', '--verify', '--end-of-options', `${at.commit}^{tree}`])).trim()
      await git(['read-tree', tree], env)
    } else {
      // The copy keeps the index's mtime: git reads an entry no older than it as racily clean and re-hashes it;
      // a fresh mtime would trust a same-size edit made in the second of the index write.
      const times = await stat(index).catch((e: NodeJS.ErrnoException) => { if (e.code !== 'ENOENT') throw e }) // no index: empty
      if (times) { await copyFile(index, temp); await utimes(temp, times.atime, times.mtime) }
      await git(['add', '-u'], env)
    }
    await git(['rm', '--cached', '-q', '--ignore-unmatch', '--', HANDOVER], env)
    return (await git(['write-tree'], env)).trim()
  } finally {
    await rm(temp, { force: true })
    await rm(`${temp}.lock`, { force: true })
  }
}

import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

// Failure case (navigator 4.1.1, 4.1.2): `io.ts` passed `$.fs` (4.1.2) and `$` to an arrow-bound helper (4.1.1) as values; the engine
// refused the module ("$.fs is used as a value ... $ is always spelled $.noun.event(...) at the call site") and no in-app module loaded.
// Success: in `io.ts` every `$.noun` is the start of a call `$.noun.event(...)`, never a value.

const HERE = dirname(fileURLToPath(import.meta.url))

/** The `$.noun` uses that are not followed by `.`, comments and strings' backticked mentions left out. */
export function engineValues(source: string): string[] {
  const code = source.replace(/\/\*[\s\S]*?\*\//g, '').replace(/(^|[^:'"`])\/\/.*$/gm, '$1')
  return [...code.matchAll(/\$\.[a-z]+(?![\w.])/g)].map(m => m[0])
}

test('the reader finds a noun used as a value and ignores calls and comments', () => {
  assert.deepEqual(engineValues('f($.fs, 1)\nawait $.fs.read(p)\n$.plugin.root\n// $.fs here'), ['$.fs'])
})

test('io.ts uses no engine noun as a value', () => {
  assert.deepEqual(engineValues(readFileSync(join(HERE, 'io.ts'), 'utf8')), [])
})

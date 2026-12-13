import { test } from 'node:test'
import assert from 'node:assert/strict'
import { existsSync, readFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

// Task 2.9 (T-3, DD-19). Success: the files that make the engine core import none of the skillery-specific modules, and
// `shell.ts` imports nothing of `lib/`, so the core can be lifted out whole. Failure: any import, re-export or dynamic
// import of a forbidden module in a core file turns this test red. A decision that belongs to a forbidden module comes
// in as a fact (the over-spawn, the model rank), never as an import.

const LIB = dirname(fileURLToPath(import.meta.url))
const FORBIDDEN = ['plan-drift', 'plan-hash', 'change', 'pr', 'mark', 'hygiene', 'lean', 'dispatch', 'attribution', 'deviations', 'view', 'actions']
const CORE = ['transcript.ts', 'gate-check.ts', 'guard.ts', 'shell.ts', 'protect.ts', 'progress.ts']
const MUST_EXIST = ['transcript.ts', 'gate-check.ts', 'guard.ts', 'shell.ts']

/** The module names a source imports from `lib/`, through `import`, `export ... from` or `import(...)`; comments are not read. */
export function libImports(source: string): string[] {
  const code = source.replace(/\/\*[\s\S]*?\*\//g, '').replace(/(^|[^:'"`])\/\/.*$/gm, '$1')
  const specs = [...code.matchAll(/\b(?:import|export)\b[^'"`;]*?\bfrom\s*['"]([^'"]+)['"]/g), ...code.matchAll(/\bimport\s*['"]([^'"]+)['"]/g),
    ...code.matchAll(/\bimport\s*\(\s*['"`]([^'"`]+)['"`]\s*\)/g), ...code.matchAll(/\brequire\s*\(\s*['"`]([^'"`]+)['"`]\s*\)/g)]
  return specs.map(m => m[1]!).filter(p => p.startsWith('.')).map(p => p.replace(/^(?:\.\.?\/)+/, '').replace(/^lib\//, '').replace(/\.(?:ts|js|mjs|tsx)$/, ''))
}
export const forbiddenImports = (source: string) => libImports(source).filter(m => FORBIDDEN.includes(m))

test('T-3 the reader: every form of import is read, comments and strings are not', () => {
  assert.deepEqual(libImports("import { a } from './x.ts'\nimport type { B } from './y.ts'"), ['x', 'y'])
  assert.deepEqual(libImports("export * from './lean.ts'\nexport { z } from './pr.ts'"), ['lean', 'pr'])
  assert.deepEqual(libImports("import './mark.ts'"), ['mark'])
  assert.deepEqual(libImports("const m = await import('./view.ts')"), ['view'])
  assert.deepEqual(libImports("import {\n  a,\n  b,\n} from './actions.ts'"), ['actions'])
  assert.deepEqual(libImports("import { a } from '../lib/change.ts'"), ['change'])
  assert.deepEqual(libImports("import { a } from 'node:path'\nimport b from 'left-pad'"), [])
  assert.deepEqual(libImports("// import { a } from './lean.ts'\n/* import { b } from './pr.ts' */\nconst s = 1"), [])
  assert.deepEqual(forbiddenImports("import { a } from './change.ts'\nimport { b } from './strict.ts'"), ['change'])
  assert.deepEqual(forbiddenImports("import { a } from './changes-helper.ts'\nimport { b } from './prefix.ts'"), [])
})

test('T-3 a forbidden import in a core file is found, so the test fails when one is added', () => {
  for (const name of FORBIDDEN) {
    for (const line of [`import { x } from './${name}.ts'`, `import type { X } from './${name}.ts'`, `export { x } from './${name}.ts'`, `const x = await import('./${name}.ts')`]) {
      assert.deepEqual(forbiddenImports(`import { y } from './strict.ts'\n${line}\n`), [name], line)
    }
  }
  const real = readFileSync(join(LIB, 'guard.ts'), 'utf8')
  assert.deepEqual(forbiddenImports(real), [])
  assert.deepEqual(forbiddenImports(`${real}\nimport { planDrift } from './plan-drift.ts'\n`), ['plan-drift'])
})

for (const file of CORE) {
  test(`T-3 core file ${file} imports none of the skillery-specific modules`, () => {
    if (!existsSync(join(LIB, file))) {
      assert.ok(!MUST_EXIST.includes(file), `${file} is part of the core and is missing`)
      return // protect.ts and progress.ts arrive in later stages; they join the check the day they exist
    }
    assert.deepEqual(forbiddenImports(readFileSync(join(LIB, file), 'utf8')), [], `${file} imports a skillery-specific module`)
  })
}

test('T-3 shell.ts imports nothing from lib/', () => {
  assert.deepEqual(libImports(readFileSync(join(LIB, 'shell.ts'), 'utf8')), [])
})

test('T-3 the core may read strict, process-drift, workflow, state, gate-check and shell, and the guard does', () => {
  const guard = libImports(readFileSync(join(LIB, 'guard.ts'), 'utf8')).sort()
  assert.deepEqual(guard, ['gate-check', 'process-drift', 'shell', 'state', 'strict', 'workflow'])
})

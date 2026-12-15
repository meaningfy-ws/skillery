import { test } from 'node:test'
import assert from 'node:assert/strict'
import { existsSync, readdirSync, readFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

// Task 2.9 (T-3, DD-19). Success: the files that make the engine core import none of the skillery-specific modules, and
// `shell.ts` imports nothing of `lib/`, so the core can be lifted out whole. Failure: any import, re-export or dynamic
// import of a forbidden module in a core file turns this test red. A decision that belongs to a forbidden module comes
// in as a fact (the over-spawn, the model rank), never as an import.

const LIB = dirname(fileURLToPath(import.meta.url))
const FORBIDDEN = ['plan-drift', 'plan-hash', 'change', 'pr', 'mark', 'hygiene', 'lean', 'dispatch', 'attribution', 'deviations', 'view', 'actions', 'role-rules']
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

/** Every skillery-specific module a core file reaches through other modules, with the path, stopping at the modules in `bridges`. */
export function transitiveForbidden(file: string, read: (name: string) => string | null, bridges: string[] = []): string[] {
  const found: string[] = []
  const seen = new Set<string>()
  const walk = (name: string, via: string[]) => {
    if (seen.has(name)) return
    seen.add(name)
    const source = read(name)
    if (source === null) return
    for (const m of libImports(source)) {
      if (FORBIDDEN.includes(m)) found.push([...via, name, m].join(' > '))
      else if (!bridges.includes(m)) walk(m, [...via, name])
    }
  }
  walk(file.replace(/\.ts$/, ''), [])
  return found
}
const readLib = (name: string) => (existsSync(join(LIB, `${name}.ts`)) ? readFileSync(join(LIB, `${name}.ts`), 'utf8') : null)

// DD-30 F-1: a core file may not reach a skillery module through another file either. Today `state.ts` does: its `reduce`
// dispatches to lean, hygiene, mark, plan-drift and the rest, and every core file reads `state.ts`. The traversal therefore
// stops at it, and what it reaches is recorded here as the one known gap (F-1), not hidden: lifting the core whole needs
// `reduce` to take its handlers in. The test fails when a core file reaches a skillery module by any other way.
const F1_BRIDGES = ['state']

test('T-3 the reader finds an import through another module', () => {
  const files: Record<string, string> = { a: "import { b } from './b.ts'", b: "import { c } from './c.ts'", c: "import { x } from './lean.ts'", s: "import { x } from './lean.ts'" }
  assert.deepEqual(transitiveForbidden('a.ts', n => files[n] ?? null), ['a > b > c > lean'])
  assert.deepEqual(transitiveForbidden('a.ts', n => files[n] ?? null, ['c']), [])
  assert.deepEqual(transitiveForbidden('a.ts', n => (n === 'a' ? "import { b } from './b.ts'\nimport { s } from './s.ts'" : files[n] ?? null), ['c']), ['a > s > lean'])
})

for (const file of CORE) {
  test(`T-3 core file ${file} reaches no skillery-specific module through another (F-1: state.ts is the one bridge)`, () => {
    if (!existsSync(join(LIB, file))) return
    assert.deepEqual(transitiveForbidden(file, readLib, F1_BRIDGES), [])
  })
}

test('T-3 F-1 is recorded: state.ts is the bridge, and it reaches skillery modules today', () => {
  assert.ok(transitiveForbidden('state.ts', readLib).length > 0, 'F-1 is fixed: remove F1_BRIDGES and this test')
})

test('R-0019 no file of lib/ imports the hook adapter or its I/O', () => {
  const bad = readdirSync(LIB).filter(f => f.endsWith('.ts') && !f.endsWith('.test.ts') && !f.includes('test-helpers'))
    .filter(f => /from\s*['"]\.\.\/(hook|hook-io|io)\.ts['"]/.test(readFileSync(join(LIB, f), 'utf8')))
  assert.deepEqual(bad, [])
})

test('T-3 shell.ts imports nothing from lib/', () => {
  assert.deepEqual(libImports(readFileSync(join(LIB, 'shell.ts'), 'utf8')), [])
})

test('T-3 the core may read strict, process-drift, workflow, state, gate-check and shell, and the guard does', () => {
  const guard = libImports(readFileSync(join(LIB, 'guard.ts'), 'utf8')).sort()
  assert.deepEqual(guard, ['gate-check', 'process-drift', 'shell', 'state', 'strict', 'workflow'])
})

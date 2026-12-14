import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

// Failure case (navigator 4.0.0): `io.ts` imported `hook-io.ts`, which imports `node:child_process`; the engine refused the
// module ("a hooks module imports its own files by relative path and `claude-code`, nothing else") and no in-app module loaded.
// Success: every file reachable from `register.tsx` by relative imports imports nothing but relative files and `claude-code`.

const HERE = dirname(fileURLToPath(import.meta.url))

/** Every module specifier a source imports, re-exports or dynamically imports; comments are not read. */
export function specifiers(source: string): string[] {
  const code = source.replace(/\/\*[\s\S]*?\*\//g, '').replace(/(^|[^:'"`])\/\/.*$/gm, '$1')
  return [...code.matchAll(/\b(?:import|export)\b[^'"`;]*?\bfrom\s*['"]([^'"]+)['"]/g), ...code.matchAll(/\bimport\s*['"]([^'"]+)['"]/g),
    ...code.matchAll(/\bimport\s*\(\s*['"`]([^'"`]+)['"`]\s*\)/g), ...code.matchAll(/\brequire\s*\(\s*['"`]([^'"`]+)['"`]\s*\)/g)].map(m => m[1]!)
}

/** The outside imports of the files reachable from `entry`, as `file: specifier`. */
export function outsideImports(entry: string): string[] {
  const seen = new Set<string>()
  const bad: string[] = []
  const walk = (file: string) => {
    if (seen.has(file)) return
    seen.add(file)
    for (const spec of specifiers(readFileSync(file, 'utf8'))) {
      if (spec.startsWith('.')) walk(resolve(dirname(file), /\.\w+$/.test(spec) ? spec : `${spec}.d.ts`))
      else if (spec !== 'claude-code') bad.push(`${file.slice(HERE.length + 1)}: ${spec}`)
    }
  }
  walk(entry)
  return bad
}

test('the reader finds relative, outside and type-only imports', () => {
  assert.deepEqual(specifiers("import { a } from 'node:fs'\nimport type { B } from './b.ts'\n// import x from 'node:os'"), ['node:fs', './b.ts'])
})

test('the in-app module imports only relative files and claude-code, all the way down', () => {
  assert.deepEqual(outsideImports(join(HERE, 'register.tsx')), [])
})

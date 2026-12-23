# Planning spike: model to prototype, gates, screen kind

Run 2026-12-22 in scratch, outside the repository, by the planner. Python 3.11 with LinkML 1.12.1,
Node 25 locally; the revised template also on Node 22.24.0. Not tried: a CI runner.

## Question

Can validated LinkML instances feed a React codebase with two adapters so that three gates reject the
faults of the success measure, naming the file, at the pinned versions? **Yes.**

## Generator facts at 1.12.1

- `gen-typescript` drops `pattern` and value bounds and types an enum slot `string` (RISK-1 confirmed).
- It emits an undefined TypeScript type `date` for date ranges, and `string` for `decimal`. Setting
  `typescriptgen.type_map` `XSDDate` to `string` and `Decimal` to `number` in process fixes both.
- `linkml-validate` rejects an unquoted YAML date (loaded as a date object); reading dates as strings
  and validating the JSON works. `linkml-convert` fails on a top-level list, so it is not used.
- The model step takes about 1.9 s.

## Pins

| Package | Version |
|---|---|
| react, react-dom | 19.3.1 |
| vite | 8.4.5 |
| @vitejs/plugin-react | 6.3.1 |
| typescript | 6.0.3 (typescript-eslint 8.77.0 needs below 6.1.0) |
| eslint | 10.17.0 (Node at least 22.13) |
| typescript-eslint | 8.77.0 |
| eslint-plugin-react-hooks | 7.1.1 |
| @playwright/test | 1.66.1 |
| @types/react, @types/react-dom | 19.3.4, 19.3.0 |

Compiler options: `strict`, `noUncheckedIndexedAccess`, `target` and `lib` ES2023 (with DOM and
DOM.Iterable), `module` ESNext, `moduleResolution` bundler, `resolveJsonModule`, `jsx` react-jsx,
`types` vite/client, `noEmit`, `skipLibCheck`. Install: 22 s, 146 MB.

## Clean run

`typecheck`, `lint`, `build` exit 0; `e2e` 1 passed, about 5 s.

## Faults

| Fault | Rejected by | File named |
|---|---|---|
| Mock record lacks a field | `tsc` | `mock.ts` |
| Live operation's signature differs | `tsc` | `live.ts` |
| Live adapter typed `any` | lint | `live.ts` |
| Instance breaks the model | model step | `model/instances/requests.yaml` |
| Lint violation, also under an `eslint-disable` comment | lint | `App.tsx` |
| `@ts-ignore`, `@ts-expect-error` | lint | the file |
| `test.skip`, `test.describe.skip` | lint | the test file |
| Tested element removed | Playwright | `tests/app.spec.ts` |

## Escapes, after the plan attack

Second run, 2026-12-22, on a copy with the files under "Tested template files" below. Each case was
seeded alone; the clean copy passed `typecheck`, `lint`, `build` and `e2e`, on Node 25 and on Node
22.24.0.

| Escape | Before | After | File named |
|---|---|---|---|
| Live operation drops a parameter (`get: () => …`) | passed `tsc` under `strict` | `tsc` | `live.ts` |
| Live operation narrows a parameter type | not run | `tsc` | `live.ts` |
| Method-style member in `port.ts` | not run | lint | `port.ts` |
| Live operation of a wrong type, or `any` | rejected | `tsc`, lint | `live.ts` |
| Live operation missing | not run | `tsc` | `live.ts` |
| Adapter not built with `adapter<Port>()` | no such rule | lint | `live.ts` |
| `live.ts` re-exports or imports the mock | not run | lint | `live.ts` |
| No `live.ts` | not run | `tsc` | `src/generated/domains.ts`, message names the missing path |
| Screen imports an adapter: `mock`, `mock.js`, dynamic | not run | lint | the screen |
| Hand JSON: static, `?raw`, dynamic, re-export, `import.meta.glob`, own `generated/` folder | not run | lint | the importing file |
| `fetch`, `window.fetch` outside `http.ts` | `window.fetch` passed a first rule | lint | the file |
| Hand-declared interface in `port.ts` | not run | lint, `tsc` | `port.ts` |
| `test.fail`, `test['skip']` | not run | lint | the test file |
| Literal rows typed in `mock.ts` | passed | **still passes** | none: a known gap |

"Not run" means the escape was not seeded against the first configuration.

**Live build.** `vite build --mode live` with `/api/requests` answered by the test shows the live rows.
**Data while running.** With the dev server up, a model edit shows nothing; after `npm run model` a hot
update still kept the old rows on screen; with the reload plugin below the new row shows.
**Preview.** `npx vite preview` failed inside a nested `npx`; the `preview` script works.
**Stage 1 order.** A `screens.csv` row with `TABLES` changed and `ROOT_SLOTS` not: `render_records.py`
stops with `KeyError: 'screens.csv'`, and `tests/test_render_records.py` renders the sample project.

## Tested template files

`src/adapter.ts`:

```ts
/** The operations of `P` whose implementation in `A` drops a parameter: TypeScript alone accepts them. */
type Dropped<P, A extends P> = {
  [K in keyof P]: P[K] extends (...a: infer X) => unknown
    ? A[K] extends (...a: infer Y) => unknown
      ? Required<X>['length'] extends Required<Y>['length'] ? never : K
      : K
    : never
}[keyof P]

export const adapter = <P>() =>
  <A extends P>(operations: A, ...dropped: [Dropped<P, A>] extends [never] ? [] : [Dropped<P, A>]): P => {
    void dropped
    return operations
  }
```

`src/generated/domains.ts`, written by the model step for a folder `src/domains/requests/`:

```ts
import { live as requestsLive } from '../domains/requests/live'
import { mock as requestsMock } from '../domains/requests/mock'
import type { Port as requestsPort } from '../domains/requests/port'

const mode = import.meta.env.MODE === 'live' ? 'live' : 'mock'
const requestsBoth: Record<'mock' | 'live', requestsPort> = { mock: requestsMock, live: requestsLive }
export const requests = requestsBoth[mode]
```

`src/http.ts`:

```ts
export async function getJson<T>(path: string): Promise<T> {
  const response = await fetch(`/api${path}`)
  if (!response.ok) throw new Error(`${path}: HTTP ${String(response.status)}`)
  return (await response.json()) as T
}
```

`vite.config.ts`:

```ts
import react from '@vitejs/plugin-react'
import { defineConfig, type Plugin } from 'vite'

/** New model data reloads the page: a hot update alone keeps the rows already on screen. */
const reloadOnData: Plugin = {
  name: 'reload-on-data',
  handleHotUpdate({ file, server }) {
    if (!file.includes('/src/generated/')) return
    server.ws.send({ type: 'full-reload' })
    return []
  },
}

export default defineConfig({ plugins: [react(), reloadOnData], publicDir: false })
```

`package.json` scripts:

```json
{
  "model": "python3 scripts/prepare_model.py prototype.json src/generated",
  "dev": "npm run model && vite",
  "build": "npm run model && vite build",
  "preview": "npm run build && vite preview --port 4173 --strictPort",
  "typecheck": "npm run model && tsc --noEmit",
  "lint": "npm run model && eslint . --max-warnings 0 --no-inline-config",
  "e2e": "playwright test"
}
```

`playwright.config.ts`: `testDir` `tests`, `retries` 0, Chromium, `webServer` `npm run preview` on port
4173 with `reuseExistingServer: false`.

`eslint.config.js`:

```js
import hooks from 'eslint-plugin-react-hooks'
import tseslint from 'typescript-eslint'

const ban = (selector, message) => ({ selector, message })
const adapter = ban('ImportDeclaration[source.value=/(^|\\/)(mock|live)(\\.[jt]sx?)?$/], ExportNamedDeclaration[source.value=/(^|\\/)(mock|live)(\\.[jt]sx?)?$/], ExportAllDeclaration[source.value=/(^|\\/)(mock|live)(\\.[jt]sx?)?$/]', 'Screens import a domain from generated/domains.')
const dynamic = ban('ImportExpression', 'No dynamic import: the bans read static imports.')
const glob = ban("MemberExpression[property.name=/^glob/][object.type='MetaProperty']", 'No import.meta.glob.')
const query = ban('ImportDeclaration[source.value=/\\?/]', 'No ?raw or ?url import.')
const json = ban('ImportDeclaration[source.value=/\\.json/]', 'Only mock.ts loads JSON, from generated/.')
const jsonAnchored = ban('ImportDeclaration[source.value=/\\.json/]:not([source.value=/^\\.\\.\\/\\.\\.\\/generated\\/[\\w-]+\\.json$/])', 'Mock data is written by the model step.')
const reexport = ban('ExportNamedDeclaration[source.value=/\\.json/], ExportAllDeclaration[source.value=/\\.json/]', 'Mock data is written by the model step.')
const skip = ban('MemberExpression[property.name=/^(skip|fixme|only|fail)$/], MemberExpression[property.value=/^(skip|fixme|only|fail)$/]', 'A gate is never passed by skipping a test.')
const type = ban("TSInterfaceDeclaration[id.name!='Port'], TSTypeAliasDeclaration", 'Domain types come from generated/types.')
const built = ban("ExportNamedDeclaration > VariableDeclaration > VariableDeclarator:not([init.callee.callee.name='adapter'][init.callee.typeArguments.params.0.typeName.name='Port'])", 'Write `adapter<Port>()({ ... })`.')
const raw = ban("MemberExpression[property.name='fetch']", 'HTTP goes through src/http.ts.')
const everywhere = [adapter, dynamic, glob, query, reexport, skip, raw]

export default tseslint.config(
  { ignores: ['dist', 'src/generated', 'test-results', 'playwright-report', '*.config.js'] },
  ...tseslint.configs.recommendedTypeChecked,
  { languageOptions: { parserOptions: { projectService: true } } },
  hooks.configs.flat.recommended,
  {
    rules: {
      'no-restricted-syntax': ['error', ...everywhere, json],
      'no-restricted-globals': ['error', 'fetch', 'XMLHttpRequest'],
      '@typescript-eslint/method-signature-style': ['error', 'property'],
      '@typescript-eslint/ban-ts-comment': ['error', { 'ts-expect-error': true, 'ts-ignore': true, 'ts-nocheck': true }],
    },
  },
  { files: ['src/domains/*/*.ts'], rules: { 'no-restricted-syntax': ['error', ...everywhere, json, type] } },
  { files: ['src/domains/*/live.ts'], rules: { 'no-restricted-syntax': ['error', ...everywhere, json, type, built] } },
  { files: ['src/domains/*/mock.ts'], rules: { 'no-restricted-syntax': ['error', ...everywhere, jsonAnchored, type, built] } },
  { files: ['src/http.ts'], rules: { 'no-restricted-globals': 'off' } },
)
```

## Screen kind

On copies of the schema and scripts: a valid `screens.csv` passes; the Turtle holds `SC-1` with
`serves` triples to `UC-W1` and `UC-B1.1`. Rejected with field `serves`: unknown `UC-W9`, an empty
cell, a cell of spaces, a scenario id `UC-W1.S2`, `C-1`. New script with an old schema: a `ValueError`
traceback, exit 1 (design D-3). Old script with `screens.csv`: skipped in silence.

## shadcn

shadcn 4.24.1 `init` fails on the template: no Tailwind, no import alias. With `tailwindcss` and
`@tailwindcss/vite` 4.3.5 and an `@/` alias added, `init` and `add button table` succeed, and
`typecheck`, `lint` and `e2e` still pass with inline lint comments ignored. No lint exemption is needed.
The two components were type-checked and linted, not used on a screen, and not run against the revised
lint configuration.

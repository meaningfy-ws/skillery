# The prototype stack

React and TypeScript on Vite, checked by `tsc`, ESLint and Playwright. `assets/template/` of this
skill is copied to `prototype/`; its `package.json` pins the versions. Run every command from
`prototype/`.

## Commands

Needs Node 22.13 or later, and LinkML in the project's `uv` environment: the model step calls it, so
every script goes through `uv run`.

| Command | Does |
|---|---|
| `npm ci` | installs the pinned packages |
| `npx playwright install chromium` | installs the test browser, once per machine |
| `uv run npm run dev` | model step, then the dev server on the mock data |
| `uv run npm run model` | rewrites `src/generated/` after a model edit; a running `dev` reloads |
| `uv run npm run typecheck` | gate: `tsc` |
| `uv run npm run lint` | gate: ESLint |
| `uv run npm run e2e` | gate: Playwright on a fresh mock build |

`prototype.json` names the model, with paths relative to it:

```json
{ "schema": "<schema path>", "instances": [{ "class": "<Class>", "file": "<instance file>" }] }
```

The model step writes `src/generated/`: `types.ts`, one `<instance file name>.json` per entry and
`domains.ts`. Never edit them.

Screens start in `src/App.tsx` and switch with `useState`; there is no router. Tests are in `tests/`.

## Adding a domain

A domain is a folder `src/domains/<domain>/`, its name a lower-case letter followed by letters or
digits, neither `mode` nor a word TypeScript reserves (`case`), with three files:

`port.ts`, the only interface, each operation written as a property:

```ts
import type { Request } from '../../generated/types'

export interface Port {
  list: () => Promise<Request[]>
}
```

`mock.ts`, on the model's instances (`requests.yaml` becomes `requests.json`):

```ts
import { adapter } from '../../adapter'
import rows from '../../generated/requests.json'
import type { Port } from './port'

export const mock = adapter<Port>()({
  list: () => Promise.resolve(rows),
})
```

For an empty instance file (`[]`), read row fields from `const requests: Request[] = rows`.

`live.ts`, on the backend:

```ts
import { adapter } from '../../adapter'
import type { Request } from '../../generated/types'
import { getJson } from '../../http'
import type { Port } from './port'

export const live = adapter<Port>()({
  list: () => getJson<Request[]>('/requests'),
})
```

The model step then exports the domain from `src/generated/domains.ts`. A screen imports it from
there, never from an adapter:

```ts
import { requests } from './generated/domains'
```

`fetch` is allowed only in `src/http.ts`. It has `getJson` alone: a write operation adds its helper
there.

## Live mode

```bash
uv run npm run dev -- --mode live
uv run npm run build -- --mode live
```

`getJson` calls `/api<path>` on the page's own origin, and the template sets no proxy. For a backend
elsewhere, add to `defineConfig` in `vite.config.ts`, with its address:

```ts
server: { proxy: { '/api': 'http://localhost:8000' } },
```

No credential goes into the prototype: Vite puts each `VITE_` variable into the page.

`e2e` always tests the mock build.

## Option: shadcn components

Not part of the template; add it, or the MCP server below, only on the user's yes. Take
components by name from the official registry, never by URL, and read the diff of `package.json` and
its lock file before a commit. `shadcn init` fails until
Tailwind and the `@/` alias are in place, so do these first:

1. `npm install --save-exact --save-dev tailwindcss@4.3.5 @tailwindcss/vite@4.3.5`
2. `vite.config.ts`: `import tailwindcss from '@tailwindcss/vite'`, add `tailwindcss()` to `plugins`,
   and `resolve: { tsconfigPaths: true }`.
3. `tsconfig.json`, in `compilerOptions`: `"paths": { "@/*": ["./src/*"] }`.
4. `src/index.css` holding `@import "tailwindcss";`, and `import './index.css'` in `src/main.tsx`.
5. `npx shadcn@4.24.1 init -d`, then `npx shadcn@4.24.1 add <component>`.

Then run the three gates.

The shadcn MCP server finds and adds them in a session. From the project root, before a new session:

```bash
claude mcp add --scope project shadcn -- npx shadcn@4.24.1 mcp -c prototype
```

Do not use `shadcn mcp init` at the project root: it installs Node packages there.

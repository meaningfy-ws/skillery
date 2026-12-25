# The static stack

Plain HTML and JavaScript, opened from disk: no package, build step or server to see a screen, and
nothing loaded from another host. Playwright tests it.

## Start

From the project root, with `<skill>` this skill's folder:

```bash
mkdir -p prototype/scripts
cp -r <skill>/assets/static/. prototype/
cp <skill>/assets/template/scripts/prepare_model.py prototype/scripts/
```

Fill `prototype/prototype.json`, the one place that names the model, with paths relative to it:

```json
{ "schema": "<schema path>", "instances": [{ "class": "<Class>", "file": "<instance file>" }] }
```

## Model step

From `prototype/`; LinkML comes from the project's `uv` environment:

```bash
uv run python scripts/prepare_model.py --static prototype.json data.js
```

It writes `data.js`, one key of `window.DATA` per instance file name: `requests.yaml` gives
`window.DATA.requests`. Run it again after a model or instance edit, then reload the page. It is
safe to rerun.

On a failure `data.js` is gone. Exit 1, an instance breaks the model: name the file and ask. Exit 2,
the step cannot run: report its message and the command. Never type rows in its place.

## The page

- `index.html` holds one `<main>` and loads `data.js`, then `app.js`. Leave the two plain scripts.
- Each screen is one function of `app.js` that replaces the content of `<main>`; there is no router.
- Data goes in as `textContent`, never `innerHTML`. No `fetch`, no library or address of another
  host.
- Each data row a screen shows is an `li` or a table body row inside `<main>`; menus are outside it.

## Show, then test

Give the person the path of `prototype/index.html`: open the page, or ask them to. In that first
reply say that the screen is not tested yet and what the test will install. Nothing is installed
before they have seen it.

Then, once, from `prototype/`, saying what you install before you run it:

```bash
npm ci
npx playwright install chromium
```

The test needs Node 22.13 or later. After the first screen and after every change:

```bash
uv run npm run e2e
```

It runs the model step and every test. A screen is ready only when this has passed; say its result.
If a test fails, fix the page, or ask if the person's request changed; never skip or delete it. If
Node, `npm ci` or the browser download is missing or fails, the page stays viewable: say the screen
is untested and what is needed. It is not ready and nothing is promoted.

## Tests

`tests/app.spec.ts` ships with the home test and `openEmptied`. Add, with each screen:

- its values: the rows or values shown equal, exactly, those read from `window.DATA` in the page; a
  detail screen is reached by clicking. Never assert typed text.
- for a screen reached without clicking a data row, no typed rows: with every list of `DATA` emptied,
  `main li, main tbody tr` counts 0.

Rewrite the home test when the first screen changes home.

## Example: a list and a detail

In `app.js`, the list replaces the body of `home`:

```js
function home() {
  const list = document.createElement('ul')
  for (const request of window.DATA.requests) {
    const open = element('button', request.title)
    open.addEventListener('click', () => detail(request))
    const item = document.createElement('li')
    item.append(open)
    list.append(item)
  }
  main.replaceChildren(element('h1', 'Requests'), list)
}

function detail(request) {
  const table = document.createElement('table')
  const body = table.createTBody()
  for (const [label, value] of [['Title', request.title], ['Status', request.status]]) {
    body.insertRow().append(element('th', label), element('td', value))
  }
  main.replaceChildren(element('h1', 'Request'), table)
}
```

In `tests/app.spec.ts`, in place of the home test:

```ts
type Request = { title: string; status: string }

const requestsOf = (page: Page) =>
  page.evaluate(() => (window as unknown as { DATA: { requests: Request[] } }).DATA.requests)

test('the request list shows the requests of the data', async ({ page }) => {
  await page.goto(url)
  const titles = (await requestsOf(page)).map((request) => request.title)

  await expect(page.locator('main li')).toHaveText(titles)
})

test('a request opens with its own title and status', async ({ page }) => {
  await page.goto(url)
  const [first] = await requestsOf(page)
  await page.getByRole('button', { name: first.title, exact: true }).click()

  await expect(page.locator('main tbody td')).toHaveText([first.title, first.status])
})

test('the request list types no rows', async ({ page }) => {
  await openEmptied(page)

  await expect(page.getByRole('heading', { name: 'Requests' })).toBeVisible()
  await expect(page.locator('main li, main tbody tr')).toHaveCount(0)
})
```

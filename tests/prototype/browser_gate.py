"""The browser gate of a prototype: it rejects a fault, and the two modes show their own data.

Then the same for a static mock: its page, and the test that ships with it.
"""

import os
import re
import shutil

import pytest
from conftest import FIXTURE, STATIC, UNTRACKED, Prototype

# A second Playwright run beside the template's own: another server, another test folder.
CONFIG = """\
import {{ defineConfig }} from '@playwright/test'

const url = 'http://localhost:{port}'

export default defineConfig({{
  testDir: '{folder}',
  retries: 0,
  use: {{ baseURL: url }},
  webServer: {{ command: '{command}', url, reuseExistingServer: false }},
}})
"""

LIVE_SPEC = """\
import { expect, test } from '@playwright/test'

test('a live build shows the rows of the backend', async ({ page }) => {
  await page.route('**/api/requests', (route) => route.fulfill({
    json: [{ id: 'R-9', title: 'From the backend', status: 'open', raised_on: '2026-12-09', cost: 1 }],
  }))

  await page.goto('/')

  await expect(page.getByRole('listitem')).toHaveText(['From the backend'])
})
"""

MODEL_EDIT_SPEC = """\
import { execFileSync } from 'node:child_process'
import { readFileSync, writeFileSync } from 'node:fs'
import { expect, test } from '@playwright/test'

const instances = 'model/instances/requests.yaml'

test('a model edit shows on the open page after the model step', async ({ page }) => {
  await page.goto('/')
  await expect(page.getByRole('button', { name: 'Renew the domain name' })).toBeVisible()

  writeFileSync(instances, readFileSync(instances, 'utf-8').replace('Renew the domain name', 'Renew both domains'))
  execFileSync('npm', ['run', 'model'])

  await expect(page.getByRole('button', { name: 'Renew both domains' })).toBeVisible()
})
"""


@pytest.fixture(scope="session", autouse=True)
def browser(installed) -> None:
    """The Chromium that matches the pinned Playwright (design D-9)."""
    deps = ["--with-deps"] if os.environ.get("CI") else []
    Prototype(installed).passes("npx", "playwright", "install", *deps, "chromium")


def run_spec(prototype: Prototype, folder: str, spec: str, port: int, command: str) -> None:
    prototype.write(f"{folder}/app.spec.ts", spec)
    prototype.write(f"{folder}.config.ts", CONFIG.format(folder=folder, port=port, command=command))
    prototype.passes("npx", "playwright", "test", "-c", f"{folder}.config.ts")


def test_clean_template_passes(template: Prototype) -> None:
    template.passes("npm", "run", "e2e")


def test_clean_fixture_passes(prototype: Prototype) -> None:
    prototype.passes("npm", "run", "e2e")


def test_removed_element_fails(prototype: Prototype) -> None:
    prototype.replace("src/App.tsx", "<h1>Requests</h1>", "")

    prototype.fails("e2e", "tests/app.spec.ts", "name: 'Requests'")


def test_live_build_reads_live(prototype: Prototype) -> None:
    command = ("npm run model && npx vite build --mode live && "
               "npx vite preview --port 4174 --strictPort")

    run_spec(prototype, "live", LIVE_SPEC, 4174, command)


def test_model_edit_shows_after_model_step(prototype: Prototype) -> None:
    run_spec(prototype, "dev", MODEL_EDIT_SPEC, 4175, "npm run dev -- --port 4175 --strictPort")


# The static mock (static-page-medium D-3, D-6): the page is opened as a file, with no server.

NO_DATA_SPEC = """\
import { expect, test } from '@playwright/test'

test('the page asks for the model step', async ({ page }) => {
  await page.goto(new URL('../index.html', import.meta.url).href)

  await expect(page.getByRole('main')).toHaveText('No data: run the model step.')
  await expect(page.getByRole('heading')).toHaveCount(0)
})
"""

# A second screen beside home, reached from a menu outside <main>.
LIST_SCREEN = """
function requests() {
  const list = document.createElement('ul')
  list.append(...window.DATA.requests.map((row) => element('li', row.title)))
  main.replaceChildren(element('h1', 'Requests'), list)
}

if (window.DATA !== undefined) {
  const open = element('button', 'Requests')
  open.addEventListener('click', requests)
  document.body.prepend(open)
}
"""

# The screen's two tests of D-6, added to the shipped file and using its `url` and `openEmptied`.
LIST_TESTS = """
test('the request list shows the requests of the data', async ({ page }) => {
  await page.goto(url)
  await page.getByRole('button', { name: 'Requests' }).click()

  const titles = await page.evaluate(() =>
    (window as unknown as { DATA: { requests: { title: string }[] } }).DATA.requests.map((r) => r.title))

  await expect(page.locator('main li')).toHaveText(titles)
  await expect(page.locator('main li', { hasText: '<b>' })).toHaveCount(1)
})

test('the request list types no rows', async ({ page }) => {
  await openEmptied(page)
  await page.getByRole('button', { name: 'Requests' }).click()

  await expect(page.getByRole('heading', { name: 'Requests' })).toBeVisible()
  await expect(page.locator('main li, main tbody tr')).toHaveCount(0)
})
"""

HOME = "the home screen says that there are no screens yet"
LISTED = "the request list shows the requests of the data"
NO_TYPED_ROWS = "the request list types no rows"

# The fixture's titles, one holding markup, as rows typed into the page in place of the data's.
TYPED_ROWS = ("[{ title: 'Replace the meeting room screen' },"
              " { title: 'Renew the <b>domain</b> name' }]")


@pytest.fixture
def static_list(static_template: Prototype) -> Prototype:
    """The static mock on the fixture model, with a request list and its two tests."""
    shutil.copytree(FIXTURE / "model", static_template.root / "model")
    static_template.write(
        "prototype.json",
        '{"schema": "model/schema.yaml",'
        ' "instances": [{"class": "Request", "file": "model/instances/requests.yaml"}]}\n',
    )
    static_template.replace("model/instances/requests.yaml",
                            "Renew the domain name", "Renew the <b>domain</b> name")
    static_template.append("app.js", LIST_SCREEN)
    static_template.append("tests/app.spec.ts", LIST_TESTS)
    return static_template


def failed_tests(mock: Prototype) -> set[str]:
    """`npm run e2e` fails; the titles under its numbered failures."""
    result = mock.run("npm", "run", "e2e")
    assert result.returncode != 0, result.stdout
    failed = set(re.findall(r"^ +\d+\) .*› (.+?)(?: ─+)? *$", result.stdout, re.MULTILINE))
    assert failed, result.stdout
    return failed


def test_static_page_without_data_says_so(static_template: Prototype) -> None:
    static_template.write("nodata/app.spec.ts", NO_DATA_SPEC)
    static_template.write("nodata.config.ts", "export default { testDir: 'nodata' }\n")

    static_template.passes("npx", "playwright", "test", "-c", "nodata.config.ts")


def test_static_clean_template_passes(static_template: Prototype) -> None:
    static_template.passes("npm", "run", "e2e")


def test_static_list_screen_passes(static_list: Prototype) -> None:
    static_list.passes("npm", "run", "e2e")


def test_static_row_typed_beside_the_data_fails(static_list: Prototype) -> None:
    static_list.replace("app.js", "main.replaceChildren(element('h1', 'Requests'), list)",
                        "list.append(element('li', 'Typed row'))\n"
                        "  main.replaceChildren(element('h1', 'Requests'), list)")

    assert failed_tests(static_list) == {LISTED, NO_TYPED_ROWS}


def test_static_data_replaced_by_typed_rows_fails(static_list: Prototype) -> None:
    static_list.replace("app.js", "window.DATA.requests.map", f"{TYPED_ROWS}.map")

    # The shown values still equal the data's: only the emptied data tells them apart.
    assert failed_tests(static_list) == {NO_TYPED_ROWS}


def test_static_removed_home_heading_fails(static_list: Prototype) -> None:
    static_list.replace("app.js", "element('h1', 'Home'), ", "")

    assert failed_tests(static_list) == {HOME}


def test_static_template_reaches_no_other_host() -> None:
    skipped = UNTRACKED(str(STATIC), [path.name for path in STATIC.rglob("*")])
    files = [
        path for path in STATIC.rglob("*")
        if path.is_file() and path.name != "package-lock.json"
        and not skipped.intersection(path.relative_to(STATIC).parts)
    ]
    assert files

    for path in files:
        text = path.read_text(encoding="utf-8")
        for address in ("http://", "https://", "fetch("):
            assert address not in text, f"{path.name} holds {address}"

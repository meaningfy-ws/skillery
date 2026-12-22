"""The browser gate of a prototype: it rejects a fault, and the two modes show their own data."""

import os

import pytest
from conftest import Prototype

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

"""The type check, lint and build of a prototype reject each fault of INV-1 and INV-2 (design D-7)."""

import pytest
from conftest import Prototype

DOMAIN = "src/domains/requests"
PORT, MOCK, LIVE = f"{DOMAIN}/port.ts", f"{DOMAIN}/mock.ts", f"{DOMAIN}/live.ts"
INSTANCES = "model/instances/requests.yaml"
APP = "src/App.tsx"
SPEC = "tests/app.spec.ts"

ADAPTER_BAN = "Screens import a domain from generated/domains"
HAND_DATA = "Mock data is written by the model step"
ONLY_MOCK = "Only mock.ts loads JSON"
GET = "get: (id: string) => getJson<Request>(`/requests/${encodeURIComponent(id)}`)"
LIST = "list: () => Promise.resolve(rows)"
LOOSE = "export const loose: any = 1\n"


def clean(prototype: Prototype) -> None:
    for script in ("typecheck", "lint", "build"):
        prototype.passes("npm", "run", script)


def test_clean_template_passes(template: Prototype) -> None:
    clean(template)


def test_clean_fixture_passes(prototype: Prototype) -> None:
    clean(prototype)


def test_missing_live_adapter_fails(prototype: Prototype) -> None:
    (prototype.root / LIVE).unlink()

    prototype.fails("typecheck", "src/generated/domains.ts", "../domains/requests/live")


@pytest.mark.parametrize("operation", [
    "get: (id: number) => getJson<Request>(`/requests/${String(id)}`)",
    "get: (id: string) => getJson<string>(`/requests/${id}`)",
])
def test_live_signature_fails(prototype: Prototype, operation: str) -> None:
    prototype.replace(LIVE, GET, operation)

    prototype.fails("typecheck", f"{LIVE}(", "error TS")


def test_dropped_parameter_fails(prototype: Prototype) -> None:
    prototype.replace(LIVE, GET, "get: () => getJson<Request>('/requests/R-1')")

    prototype.fails("typecheck", f"{LIVE}(", "error TS")


def test_live_any_fails(prototype: Prototype) -> None:
    prototype.replace(LIVE, GET, "get: (id: string): any => getJson(`/requests/${id}`)")

    prototype.fails("lint", LIVE, "no-explicit-any")


def test_mock_missing_field_fails(prototype: Prototype) -> None:
    short = "({ id, title, status, raised_on }) => ({ id, title, status, raised_on })"
    prototype.replace(MOCK, LIST, f"list: () => Promise.resolve(rows.map({short}))")

    prototype.fails("typecheck", f"{MOCK}(", "cost")


@pytest.mark.parametrize(("text", "rule"), [
    ("export { mock as live } from './mock'\n", ADAPTER_BAN),
    ("import { mock } from './mock'\nexport const live = mock\n", ADAPTER_BAN),
])
def test_live_is_mock_fails(prototype: Prototype, text: str, rule: str) -> None:
    prototype.write(LIVE, text)

    prototype.fails("lint", LIVE, rule)


@pytest.mark.parametrize(("text", "rule"), [
    ("import { mock } from './domains/requests/mock'\nexport const direct = mock\n", ADAPTER_BAN),
    ("import { mock } from './domains/requests/mock.js'\nexport const direct = mock\n", ADAPTER_BAN),
    ("export const direct = () => import('./domains/requests/mock')\n", "No dynamic import"),
    ("import { mock } from './domains/requests/mock/index'\nexport const direct = mock\n", ADAPTER_BAN),
], ids=["static", "with-extension", "dynamic", "folder-index"])
def test_adapter_import_fails(prototype: Prototype, text: str, rule: str) -> None:
    prototype.append(APP, text)

    prototype.fails("lint", APP, rule)


# A live adapter that drops `get`'s parameter; only lint can tell, so each shape of it must be linted.
UNBUILT = """\
import type {{ Request }} from '{up}/generated/types'
import type {{ Port }} from '{port}'
{declare} = {{
  list: () => Promise.resolve([] as Request[]),
  get: () => Promise.resolve(undefined),
}}
{export}
"""
PLAIN = UNBUILT.format(up="../..", port="./port", declare="const impl: Port", export="EXPORT")
NOT_BUILT = "Write `adapter<Port>()({ ... })`"
FAKE = """\
{head}
import type {{ Port }} from './port'
export const live = adapter<Port>()({{
  list: () => Promise.resolve([]), get: () => Promise.resolve(undefined),
}})
"""


@pytest.mark.parametrize(("name", "up", "port"), [
    ("live.tsx", "../..", "./port"),
    ("live/index.ts", "../../..", "../port"),
], ids=["tsx", "folder"])
def test_unlinted_adapter_shape_fails(prototype: Prototype, name: str, up: str, port: str) -> None:
    (prototype.root / LIVE).unlink()
    text = UNBUILT.format(up=up, port=port, declare="export const live: Port", export="")
    prototype.write(f"{DOMAIN}/{name}", text)

    prototype.fails("lint", f"{DOMAIN}/{name}", NOT_BUILT)


def test_folder_adapter_needs_template_adapter(prototype: Prototype) -> None:
    # One folder deeper, `../../adapter` is a hand-written `src/domains/adapter.ts`, not the template's.
    (prototype.root / LIVE).unlink()
    prototype.write("src/domains/adapter.ts", "export const adapter = <P,>() => (o: P): P => o\n")
    text = FAKE.format(head="import { adapter } from '../../adapter'").replace("'./port'", "'../port'")
    prototype.write(f"{DOMAIN}/live/index.ts", text)

    prototype.fails("lint", f"{DOMAIN}/live/index.ts", NOT_BUILT)

    prototype.write(f"{DOMAIN}/live/index.ts", text.replace("'../../adapter'", "'../../../adapter'"))
    prototype.passes("npm", "run", "lint")


@pytest.mark.parametrize("text", [
    PLAIN.replace("EXPORT", "export { impl as live }"),
    PLAIN.replace("EXPORT", "export default impl\nexport { impl as live }"),
    "export * from './other'\n",
    FAKE.format(head="const adapter = <P,>() => (o: P): P => o"),
    FAKE.format(head="import { adapter } from './other'"),
], ids=["specifier", "default", "star", "local-adapter", "foreign-adapter"])
def test_adapter_bypass_fails(prototype: Prototype, text: str) -> None:
    prototype.write(f"{DOMAIN}/other.ts",
                    "export const adapter = <P,>() => (o: P): P => o\nexport const live = 1\n")
    prototype.write(LIVE, text)

    prototype.fails("lint", LIVE, NOT_BUILT)


def alias(prototype: Prototype, target: str) -> None:
    prototype.replace("package.json", '"type": "module",', f'"type": "module",\n  "imports": {{"#m": "{target}"}},')


@pytest.mark.parametrize(("file", "text"), [
    (APP, "import { mock } from '#m'\nexport const direct = mock\n"),
    (LIVE, "export { mock as live } from '#m'\n"),
], ids=["screen", "live"])
def test_aliased_mock_fails(prototype: Prototype, file: str, text: str) -> None:
    alias(prototype, f"./{MOCK}")
    prototype.write(file, prototype.read(file) + text if file == APP else text)

    prototype.fails("lint", file, "No # import alias")


def test_aliased_json_fails(prototype: Prototype) -> None:
    prototype.write("src/hand.json", "[]\n")
    alias(prototype, "./src/hand.json")
    prototype.append(APP, "import hand from '#m'\nexport const rows = hand\n")

    prototype.fails("lint", APP, "No # import alias")


def test_hand_declaration_fails(prototype: Prototype) -> None:
    prototype.write("src/hand.json", "[]\n")
    prototype.write("src/hand.d.ts", "declare const rows: string[]\nexport default rows\n")
    prototype.append(APP, "import hand from './hand'\nexport const rows = hand\n")

    prototype.fails("lint", "src/hand.d.ts", "No hand-written declaration file")


def test_extensionless_json_fails(prototype: Prototype) -> None:
    prototype.write("src/hand.json", "[]\n")
    # No JSON name in the import, typed by an ambient module in a `.ts` file: the bundler still loads it.
    prototype.write("src/ambient.ts", "declare module '*/hand' {\n  const rows: string[]\n  export default rows\n}\n")
    prototype.append(APP, "import hand from './hand'\nexport const rows = hand\n")

    prototype.fails("lint", "src/ambient.ts", "No ambient module declaration")


def test_unlinted_root_file_fails(prototype: Prototype) -> None:
    prototype.write("x.config.js", "import { mock } from './src/domains/requests/mock'\nexport const direct = mock\n")
    prototype.write("x.config.d.ts", "export declare const direct: unknown\n")
    prototype.append(APP, "import { direct } from '../x.config'\nexport const rows = direct\n")

    prototype.fails("lint", "x.config.js")


@pytest.mark.parametrize(("file", "hand", "text", "rule"), [
    (APP, "src/hand.json", "import hand from './hand.json'\nexport const rows = hand\n", ONLY_MOCK),
    (APP, "src/hand.json", "import hand from './hand.json?raw'\nexport const rows = hand\n",
     "No ?raw or ?url import"),
    (APP, "src/hand.json", "export const rows = () => import('./hand.json')\n", "No dynamic import"),
    (APP, "src/hand.json", "export { default as rows } from './hand.json'\n", HAND_DATA),
    (APP, "src/hand.json", "export const rows = import.meta.glob('./*.json')\n", "No import.meta.glob"),
    (MOCK, f"{DOMAIN}/generated/hand.json",
     ("import hand from './generated/hand.json'\nexport const extra = adapter<Port>()({ ...mock, "
      "list: () => Promise.resolve(hand) })\n"), HAND_DATA),
], ids=["static", "raw", "dynamic", "re-export", "glob", "own-generated-folder"])
def test_hand_json_fails(prototype: Prototype, file: str, hand: str, text: str, rule: str) -> None:
    prototype.write(hand, "[]\n")
    prototype.append(file, text)

    prototype.fails("lint", file, rule)


@pytest.mark.parametrize("script", ["typecheck", "lint", "build"])
def test_bad_instance_stops_gates(prototype: Prototype, script: str) -> None:
    prototype.replace(INSTANCES, "  title: Renew the domain name\n", "")

    prototype.fails(script, f"{INSTANCES}: ", "'title' is a required property")


def test_hand_type_fails(prototype: Prototype) -> None:
    prototype.append(PORT, "export interface Extra {\n  id: string\n}\n")

    prototype.fails("lint", PORT, "Domain types come from generated/types")


def test_lint_violation_fails(prototype: Prototype) -> None:
    prototype.append(APP, LOOSE)

    prototype.fails("lint", APP, "no-explicit-any")


@pytest.mark.parametrize(("comment", "rule"), [
    ("// eslint-disable-next-line", "no-explicit-any"),
    ("// @ts-ignore", "ban-ts-comment"),
    ("// @ts-expect-error", "ban-ts-comment"),
])
def test_suppression_fails(prototype: Prototype, comment: str, rule: str) -> None:
    prototype.append(APP, f"{comment}\n{LOOSE}")

    prototype.fails("lint", APP, rule)


@pytest.mark.parametrize("mark", ["skip", "fixme", "only", "fail"])
def test_skipped_test_fails(prototype: Prototype, mark: str) -> None:
    prototype.append(SPEC, f"\ntest.{mark}('left out', () => {{}})\n")

    prototype.fails("lint", SPEC, "A gate is never passed by skipping a test")

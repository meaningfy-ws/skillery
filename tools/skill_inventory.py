#!/usr/bin/env python3
"""Generate the catalogue map (architecture/modules/architecture/pages/catalogue-map.adoc):
Mermaid diagrams plus per-bundle and per-facet tables — not a flat database dump.

Deterministic — a pure function of `skills/*/SKILL.md` frontmatter/body,
`agents/*.md` frontmatter, `bundles.yaml` (read via `tools/bundle_gen`) and
`facets.yaml` (the one facet vocabulary, each value with its one-line
explanation). Every skill and agent declares one value per facet under its
frontmatter `metadata`; a missing or unknown value fails generation (see
`facet_gaps`) rather than silently dropping the artifact from a table.
It also renders the generated blocks of the bundle pages (pages/bundles/). Pages are
AsciiDoc; README.md and the skills' files stay Markdown.

DO NOT hand-edit the generated doc; regenerate via `python -m tools.skill_inventory`
(or `make skill-inventory`). `tests/test_skill_inventory.py` fails the build on
drift, the same codegen-freshness pattern as `tools/bundle_gen`'s gate.

The map draws one diagram per bundle (containment, and `loads`: agent -> a skill in its
`skills:` list) and one of the bundle requirements (`requires:` in bundles.yaml).
Skill -> skill dependencies and related skills stay in the per-bundle tables.
"""

from __future__ import annotations

import json
import posixpath
import re
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Literal, TypedDict

import yaml

from tools.bundle_gen import gen as bundle_gen

SKILLS_DIR = "skills"
FACETS_FILE = "facets.yaml"
PAGES_DIR = "docs/modules/ROOT/pages"
NAV_OUTPUT = "docs/modules/ROOT/nav.adoc"
ARCHITECTURE_PAGES_DIR = "architecture/modules/architecture/pages"
OUTPUT = f"{ARCHITECTURE_PAGES_DIR}/catalogue-map.adoc"
# The top folders of PAGES_DIR in the menu's order; a folder not named here follows, by name.
NAV_SECTIONS = ("bundles", "practice", "environment", "development")
USE_CASES_DIR = "architecture/use-cases"
USE_CASES_OUTPUT = f"{PAGES_DIR}/use-cases/index.adoc"
GAP_MAP_OUTPUT = f"{PAGES_DIR}/development/use-case-gap-map.adoc"
BUNDLES_DIR = f"{PAGES_DIR}/bundles"
PRACTICE_PAGE = f"{PAGES_DIR}/practice/index.adoc"
HOME_PAGE = f"{PAGES_DIR}/index.adoc"
SALES_PAGE = f"{BUNDLES_DIR}/meaningfy-sales/sales-agent.adoc"
SALES_SKILL = "skills/sales-operations"
DEPENDENCIES_FILE = "dependencies.yaml"
# The docs whose tables render from the register, between GENERATED:dependencies:<table> markers.
DEPENDENCY_DOCS = (
    f"{PAGES_DIR}/development/external-dependencies.adoc",
    f"{PAGES_DIR}/environment/mcp-setup.adoc",
    f"{PAGES_DIR}/environment/setup.adoc",
    "skills/skill-orchestration/assets/install.md",
)
# The role inventory renders the role page and, between GENERATED:inventory:activities markers, the
# activity table (agent-runtime D-7).
ROLE_INVENTORY = "skills/guardrails/assets/role-inventory.json"
ROLES_DOC = f"{PAGES_DIR}/development/agent-roles.adoc"
ACTIVITY_DOC = "skills/guardrails/references/activity-tools.md"
DEPENDENCY_KINDS = ("plugin", "skill", "cli-tool", "mcp-server", "service", "framework")
USE_CASE_STATUSES = ("covered", "partial", "missing")
CORE_BUNDLE = "meaningfy-core"

_FRONTMATTER = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)
_RELATED = re.compile(r"\*\*Related:\*\*\s*(.+?)(?:\n\n|\Z)", re.DOTALL)
_DELEGATES = re.compile(
    r"\*\*(?:This skill )?delegates:?\*\*\s*(.+?)(?=\n\*\*|\n\n|\n##|\Z)", re.DOTALL | re.IGNORECASE
)
_BACKTICKED = re.compile(r"`([a-z0-9][a-z0-9-]*)`")

_SKILL_FILL = "#1e1e1e"
_NODE_TEXT = "#ffffff"
_AGENT_FILL = "#5a2d82"


class Bundle(TypedDict):
    """One bundle of bundles.yaml, as `_bundles` reads it."""

    name: str
    description: str
    audience: str
    skills: list[str]
    agents: list[str]
    requires: list[str]
    mods: list[str]


class Skill(TypedDict):
    """What `collect` reads of one skill."""

    summary: str
    related: list[str]
    depends_on: list[str]
    facets: dict[str, object]
    template_folder: str | None
    workflow: bool
    typed_only: bool


class Agent(TypedDict):
    """What `collect_agents` reads of one agent."""

    summary: str
    skills: list[str]
    loads: list[str]
    facets: dict[str, object]
    type: str | None


class Workflow(TypedDict):
    """One workflow file a skill hosts, as `_workflows` reads it."""

    title: str
    skill: str
    leads: list[str]
    phases: list[str]


class UseCase(TypedDict, total=False):
    """One use case: its catalogue.yaml and the fields `_use_case` reads from spec.md."""

    area: str
    status: str
    change: str
    served_by: dict[str, list[str]]
    id: str
    title: str
    primary_actor: str
    trigger: str
    success_guarantee: str
    file: str
    confidence: str
    question: str


class Dependency(TypedDict, total=False):
    """One entry of dependencies.yaml; only the keys this module reads by name."""

    name: str
    kind: str
    summary: str
    used_by: str
    skills: list[str]
    claude_install: str
    optional: bool
    per_project: bool
    bundle: str


class Role(TypedDict, total=False):
    """One role of the role inventory."""

    model: str | None
    agents: list[str]
    played_by: list[str]
    spawn: str
    tools: dict[str, list[str]]
    bypass: list[str]
    effort: str
    activity: str


class Activity(TypedDict):
    """One activity of the role inventory."""

    activity: str
    agents: list[str]
    use: str
    fallback: str


class Inventory(TypedDict):
    """The role inventory; only the keys this module reads."""

    models: dict[str, str]
    runs: dict[str, str]
    roles: dict[str, Role]
    activities: list[Activity]


def _skill_dirs(repo: Path) -> dict[str, Path]:
    root = repo / SKILLS_DIR
    return {
        p.name: p / "SKILL.md"
        for p in sorted(root.iterdir())
        if p.is_dir() and (p / "SKILL.md").exists()
    }


def _frontmatter(text: str) -> dict[str, object]:
    """Parse the YAML frontmatter tolerantly — some descriptions contain
    unquoted colons that trip a strict YAML parser (the platform's own loader
    is lenient), so fall back to a line-by-line `key: value` read. Mirrors
    `tools/repo_lint/lint.py`'s `_frontmatter` (kept independent rather than
    imported — a few lines, not worth coupling two separately-evolving tools)."""
    m = _FRONTMATTER.match(text)
    if not m:
        return {}
    block = m.group(1)
    try:
        data = yaml.safe_load(block)
        if isinstance(data, dict):
            return data
    except yaml.YAMLError:
        pass
    out: dict[str, object] = {}
    for line in block.splitlines():
        mm = re.match(r"^([A-Za-z][\w-]*):\s?(.*)$", line)
        if mm:
            out.setdefault(mm.group(1), mm.group(2).strip())
    return out


def _first_sentence(description: str) -> str:
    """Trim a dense, trigger-packed frontmatter description to its first
    sentence — the full text is duplicated triggers/keywords, not prose meant
    to read as a table cell."""
    description = " ".join(description.split())
    m = re.search(r"^(.*?[.!?])(\s|$)", description)
    return m.group(1) if m else description


def _related(body: str) -> list[str]:
    m = _RELATED.search(body)
    if not m:
        return []
    return _BACKTICKED.findall(m.group(1))


def _depends_on(body: str, all_names: set[str], self_name: str) -> list[str]:
    """Skills this one explicitly DELEGATES to (a stronger, narrower claim than
    "Related") — parsed from its own text, filtered to first-party skills."""
    m = _DELEGATES.search(body)
    if not m:
        return []
    found = dict.fromkeys(_BACKTICKED.findall(m.group(1)))  # dedupe, keep order
    return [n for n in found if n in all_names and n != self_name]


def _metadata(fm: Mapping[str, object]) -> dict[str, object]:
    meta = fm.get("metadata")
    return meta if isinstance(meta, dict) else {}


def load_facets(repo: Path) -> dict[str, dict[str, str]]:
    """facets.yaml as {facet: {value: one-line explanation}}, in file order."""
    facets: dict[str, dict[str, str]] = yaml.safe_load(
        (repo / FACETS_FILE).read_text(encoding="utf-8")
    )["facets"]
    return facets


def load_skill_facets(repo: Path) -> dict[str, dict[str, str]]:
    """The `skill_facets:` block of facets.yaml (facets of skills only), {} when absent."""
    doc = yaml.safe_load((repo / FACETS_FILE).read_text(encoding="utf-8"))
    return doc.get("skill_facets") or {}


_TEMPLATE_FOLDERS = ("templates", "assets/templates")


def _bundles(repo: Path) -> list[Bundle]:
    """Bundles in bundles.yaml's own order, each with its blurb, skill and agent
    lists and its explicit requirements (core is implicit, never listed)."""
    return [
        {
            "name": b["name"],
            "description": b["description"],
            "audience": b["audience"],
            "skills": b["skills"],
            "agents": b["agents"],
            "requires": b.get("requires", []),
            "mods": b.get("mods", []),
        }
        for b in bundle_gen.load(repo)["bundles"]
    ]


def collect(repo: Path) -> tuple[list[Bundle], dict[str, Skill]]:
    """Returns (bundles, skills_by_name) — skills_by_name carries
    summary/related/depends_on/facets."""
    bundles = _bundles(repo)
    paths = _skill_dirs(repo)
    all_names = set(paths)
    skills: dict[str, Skill] = {}
    for name, path in paths.items():
        text = path.read_text(encoding="utf-8")
        fm = _frontmatter(text)
        skills[name] = {
            "summary": _first_sentence(str(fm.get("description", ""))),
            "related": _related(text),
            "depends_on": _depends_on(text, all_names, name),
            "facets": _metadata(fm),
            "template_folder": next(
                (f for f in _TEMPLATE_FOLDERS if (path.parent / f).is_dir()), None
            ),
            "workflow": any((path.parent / "assets/workflows").glob("*.workflow.json")),
            "typed_only": fm.get("disable-model-invocation") is True,
        }
    return bundles, skills


def collect_agents(repo: Path, bundles: list[Bundle], skills: dict[str, Skill]) -> dict[str, Agent]:
    """Agents in bundle order, each with its summary, facets and the skills it
    loads (`loads` = first-party only, the Map's edges; `skills` = the full list)."""
    agents: dict[str, Agent] = {}
    for b in bundles:
        for name in b["agents"]:
            fm = bundle_gen.agent_frontmatter(repo, name)[0]
            listed = fm.get("skills") or []
            agents[name] = {
                "summary": _first_sentence(str(fm.get("description", ""))),
                "skills": listed,
                "loads": [s for s in listed if s in skills],
                "facets": _metadata(fm),
                "type": fm.get("type"),
            }
    return agents


def facet_gaps(
    bundles: list[Bundle],
    skills: dict[str, Skill],
    agents: dict[str, Agent],
    facets: dict[str, dict[str, str]],
    skill_facets: dict[str, dict[str, str]] | None = None,
) -> list[str]:
    """Every listed skill and agent must declare every facet with a value from
    facets.yaml — fails generation instead of silently leaving a table row out.
    A skill's `type` (`skill_facets`) may be absent (`skill_type_declared` owns presence),
    but a value outside the vocabulary is a gap."""
    named: list[tuple[str, Skill | Agent]] = [
        (n, skills[n]) for b in bundles for n in b["skills"] if n in skills
    ]
    named += list(agents.items())
    gaps = []
    for name, data in named:
        for facet, values in facets.items():
            value = data["facets"].get(facet)
            if value is None:
                gaps.append(f"{name}: missing metadata.{facet}")
            elif value not in values:
                gaps.append(f"{name}: metadata.{facet} '{value}' is not in {FACETS_FILE}")
    for name, data in named:
        if name not in skills:
            continue
        for facet, values in (skill_facets or {}).items():
            value = data["facets"].get(facet)
            if value is not None and (not isinstance(value, str) or value not in values):
                gaps.append(f"{name}: metadata.{facet} '{value}' is not in {FACETS_FILE}")
    return sorted(gaps)


GITHUB = "https://github.com/meaningfy-ws/skillery"
# Characters AsciiDoc would read inside a plain code span.
_SPAN_SPECIAL = re.compile(
    r"""[*_#^~+{<\[\]'"\\|]|\.\.\.|->|=>|<-|<=|--|\((?:C|R|TM)\)|&#?\w+;|://"""
)
_INLINE = re.compile(
    r"(?<!`)(?P<tick>`+)(?!`)(?P<code>.+?)(?<!`)(?P=tick)(?!`)"
    r"|\[(?P<label>(?:`[^`]*`|[^\[\]`])*)\]\((?P<target>[^)\s]+)\)"
    r"|\*\*(?P<bold>.+?)\*\*"
    r"|(?<![\w*])\*(?=[^\s*])(?P<italic>.+?)(?<=[^\s*])\*(?![\w*])",
    re.DOTALL,
)
_QUOTES = "\"'`"
_PLUS = "+"


def _code_span(inner: str, before: str, after: str) -> str:
    """One AsciiDoc code span that shows `inner` letter for letter."""
    special = _SPAN_SPECIAL.search(inner)
    edge = inner != inner.strip()
    # AsciiDoc opens no constrained span beside a letter or a quote, nor after ; : } +
    tight = any(c.isalnum() or c in _QUOTES for c in (before, after) if c) or before in tuple(
        ";:}+"
    )
    if not (special or edge or tight):
        return f"`{inner}`"
    if not (edge or tight) and _PLUS not in inner:
        return f"`+{inner}+`"
    if not (special or edge):
        return f"``{inner}``"
    return "``pass:c[" + inner.replace("]", "\\]") + "]``"


def _link(target: str, label: str, base: str) -> str:
    """A link written in Markdown from the folder `base`: in-page, another page of the site, or a
    file of the repository, which the site reaches on GitHub."""
    if target.startswith(("http:", "https:", "mailto:")):
        return f"{target}[{label}]"
    path, _, fragment = target.partition("#")
    if not path:
        return f"<<{fragment},{label}>>"
    full = posixpath.normpath(posixpath.join(base, path))
    anchor = f"#{fragment}" if fragment else ""
    if full.startswith(f"{PAGES_DIR}/") and full.endswith((".md", ".adoc")):
        page = re.sub(
            r"(^|/)README\.(md|adoc)$", r"\1index.adoc", full.removeprefix(f"{PAGES_DIR}/")
        )
        return f"xref:{page.removesuffix('.md').removesuffix('.adoc')}.adoc{anchor}[{label}]"
    folder = path.endswith("/") or not posixpath.splitext(full)[1]
    return f"link:{GITHUB}/{'tree' if folder else 'blob'}/develop/{full}{anchor}[{label}]"


def _adoc(markdown: str, *, table: bool = True, base: str = "") -> str:
    """The inline Markdown of a source file (code spans, links, bold, italic) as AsciiDoc; `table`
    escapes the cell separator, `base` is the folder its relative links are written from."""
    base = base or f"{PAGES_DIR}/development"

    def plain(text: str) -> str:
        return text.replace("|", "\\|") if table else text

    out, end = [], 0
    for m in _INLINE.finditer(markdown):
        out.append(plain(markdown[end : m.start()]))
        end = m.end()
        if m["code"] is not None:
            inner = m["code"].replace("\\|", "|") if table else m["code"]
            out.append(
                plain(
                    _code_span(inner, markdown[m.start() - 1 : m.start()], markdown[end : end + 1])
                )
            )
        elif m["label"] is not None:
            out.append(_link(m["target"], _adoc(m["label"], table=table, base=base), base))
        elif m["bold"] is not None:
            out.append(f"*{_adoc(m['bold'], table=table, base=base)}*")
        else:
            out.append(f"_{_adoc(m['italic'], table=table, base=base)}_")
    out.append(plain(markdown[end:]))
    return "".join(out)


def _xref(page: str, label: str) -> str:
    return f"xref:{page}.adoc[{label}]"


def _github(path: str, label: str) -> str:
    """A link to a file, or with a trailing `/` a folder, of the repository on GitHub."""
    kind = "tree" if path.endswith("/") else "blob"
    return f"link:{GITHUB}/{kind}/develop/{path.rstrip('/')}[{label}]"


def _table(heads: list[str], rows: list[list[str]]) -> list[str]:
    """An AsciiDoc table, one line per cell; the cells are AsciiDoc already."""
    out = ["|===", "| " + " | ".join(heads)]
    for row in rows:
        out += ["", *(f"| {cell}".rstrip() for cell in row)]
    return [*out, "|===", ""]


def _mermaid(lines: list[str]) -> str:
    return "\n".join(["[mermaid]", "....", *lines, "...."])


def _node_id(name: str) -> str:
    return "s_" + name.replace("-", "_")


def _agent_id(name: str) -> str:
    return "a_" + name.replace("-", "_")


def _bundle_id(name: str) -> str:
    return "b_" + name.replace("-", "_")


def render_map(bundle: Bundle, skills: dict[str, Skill], agents: dict[str, Agent]) -> str:
    """One bundle: its agents, its skills and mods, and what each agent loads, which may be a skill
    of another bundle."""
    own = [s for s in bundle["skills"] if s in skills]  # external skills are not first-party rows
    loaded = [s for a in bundle["agents"] for s in agents[a]["loads"]]
    lines = ["flowchart LR"]
    lines += [f'  {_node_id(s)}["{s}"]' for s in dict.fromkeys([*own, *loaded])]
    lines += [f'  {_agent_id(a)}{{{{"{a}"}}}}' for a in bundle["agents"]]
    lines += [f'  m_{m.replace("-", "_")}["{m} (mod)"]' for m in bundle["mods"]]
    lines += [
        f"  {_agent_id(a)} -.-> {_node_id(s)}" for a in bundle["agents"] for s in agents[a]["loads"]
    ]
    lines += [
        f"  style {_node_id(s)} fill:{_SKILL_FILL},color:{_NODE_TEXT},stroke:#000" for s in own
    ]
    lines += [
        f"  style {_agent_id(a)} fill:{_AGENT_FILL},color:{_NODE_TEXT},stroke:#000"
        for a in bundle["agents"]
    ]
    return _mermaid(lines)


def render_requirements(bundles: list[Bundle]) -> str:
    """bundle -> required bundle, from bundles.yaml `requires:` (core implicit)."""
    lines = ["flowchart LR"]
    for b in bundles:
        lines.append(f'  {_bundle_id(b["name"])}["{b["name"]}"]')
    for b in bundles:
        for target in b["requires"]:
            lines.append(f"  {_bundle_id(b['name'])} --> {_bundle_id(target)}")
    return _mermaid(lines)


def _codes(names: list[str]) -> str:
    return ", ".join(f"`{x}`" for x in names) if names else "—"


def render_by_facet(
    bundles: list[Bundle],
    skills: dict[str, Skill],
    agents: dict[str, Agent],
    facets: dict[str, dict[str, str]],
    skill_facets: dict[str, dict[str, str]] | None = None,
) -> list[str]:
    """One table per facet: value (with its facets.yaml line) -> skills and agents;
    then one per `skill_facets` facet, skills only."""
    members = [n for b in bundles for n in b["skills"] if n in skills] + list(agents)
    out = [
        "== By facet",
        "",
        f"One table per facet in {_github(FACETS_FILE, f'`{FACETS_FILE}`')}: each value, its one-line "
        "explanation, and the skills and agents (_agent_ marked) that declare it. "
        "Skill-only facets (`+skill_facets+`) list skills alone.",
        "",
    ]
    for facet, values in facets.items():
        rows = []
        for value, meaning in values.items():
            names = [
                f"`{n}` _(agent)_" if n in agents else f"`{n}`"
                for n in members
                if (agents.get(n) or skills[n])["facets"].get(facet) == value
            ]
            rows.append([f"`{value}`", _adoc(meaning), ", ".join(names) or "—"])
        out += [f"=== {facet}", "", *_table(["Value", "Meaning", "Skills and agents"], rows)]
    for facet, values in (skill_facets or {}).items():
        rows = []
        for value, meaning in values.items():
            names = [
                f"`{n}`" for n in members if n in skills and skills[n]["facets"].get(facet) == value
            ]
            rows.append([f"`{value}`", _adoc(meaning), ", ".join(names) or "—"])
        out += [f"=== {facet}", "", *_table(["Value", "Meaning", "Skills"], rows)]
    return out


_METHODOLOGY = "methodology"


def render_type_work_list(bundles: list[Bundle], skills: dict[str, Skill]) -> list[str]:
    """`## Type work list`: mixed skills (not a template, yet with a templates folder) and
    methodologies without a workflow file — both computed, so the drift test keeps them true."""
    listed = [(b["name"], n) for b in bundles for n in b["skills"] if n in skills]
    mixed = [
        (n, skills[n]["facets"]["type"], skills[n]["template_folder"])
        for _, n in listed
        if skills[n]["facets"].get("type") not in (None, "template")
        and skills[n]["template_folder"]
    ]
    bare = [
        (n, bundle)
        for bundle, n in listed
        if skills[n]["facets"].get("type") == _METHODOLOGY and not skills[n]["workflow"]
    ]
    mixed_rows = [[f"`{n}`", f"`{t}`", f"`{f}`"] for n, t, f in mixed] or [["—"] * 3]
    bare_rows = [[f"`{n}`", b] for n, b in bare] or [["—"] * 2]
    return [
        "== Type work list",
        "",
        "Computed from the skill folders; each row is work left for the skill's type. *Mixed*: "
        "a skill that is not a `template` yet holds a templates folder. *Methodologies without a "
        "workflow file*: no `+assets/workflows/*.workflow.json+`.",
        "",
        "=== Mixed skills",
        "",
        *_table(["Skill", "Type", "Folder"], mixed_rows),
        "=== Methodologies without a workflow file",
        "",
        *_table(["Skill", "Bundle"], bare_rows),
    ]


def render(
    bundles: list[Bundle],
    skills: dict[str, Skill],
    agents: dict[str, Agent],
    facets: dict[str, dict[str, str]],
    skill_facets: dict[str, dict[str, str]] | None = None,
) -> str:
    total = sum(len([s for s in b["skills"] if s in skills]) for b in bundles)
    facet_names = list(facets)
    skill_facet_names = list(skill_facets or {})
    header = [
        "= Catalogue map",
        "",
        "// GENERATED: by `python -m tools.skill_inventory` (or `make skill-inventory`).",
        "// DO NOT hand-edit. Source: each skill's SKILL.md frontmatter/body, each",
        "// agent's frontmatter (agents/*.md), bundles.yaml and facets.yaml.",
        "// tests/test_skill_inventory.py fails the build if this drifts.",
        "",
        f"{total} skills and {len(agents)} agents across {len(bundles)} bundles (role bundles plus the "
        "`vault-assistant` workflow bundle). Install `meaningfy-core` plus the bundle(s) matching your "
        "role, and the bundles they require — see <<bundle-requirements,Bundle requirements>> and the root "
        f"{_github('README.md', '`README.md`')}.",
        "",
        "== Bundle requirements",
        "",
        "An arrow is _requires_ (bundle → bundle it needs installed too), from `+requires:+` in "
        f"{_github('bundles.yaml', '`bundles.yaml`')}. Every bundle implicitly requires `{CORE_BUNDLE}`, which is "
        "never drawn.",
        "",
        render_requirements(bundles),
        "",
        "== One diagram per bundle",
        "",
        "*Dark rectangles* are the bundle's skills, *purple hexagons* its agents. A dotted line is _loads_ "
        "(agent → a first-party skill in its `+skills:+` list); a plain rectangle is a loaded skill of "
        "another bundle. What a skill depends on and relates to is in the bundle's table below.",
        "",
        *(
            part
            for b in bundles
            for part in (f"=== {b['name']} diagram", "", render_map(b, skills, agents), "")
        ),
    ]
    body = []
    all_names = facet_names + skill_facet_names
    heads = ["Skill / agent", "Summary", *all_names, "Depends on / loads", "Related"]
    for b in bundles:
        rows = []
        for name in b["skills"]:
            data = skills.get(name)
            if data is None:  # external (e.g. superpowers) — no first-party SKILL.md to describe
                continue
            rows.append(
                [
                    _github(f"skills/{name}/SKILL.md", f"`{name}`"),
                    _adoc(data["summary"]),
                    *(f"`{data['facets'].get(f, '—')}`" for f in all_names),
                    _codes(data["depends_on"]),
                    _codes(data["related"]),
                ]
            )
        for name in b["agents"]:  # an agent has no skill facet: shown `—`
            agent = agents[name]
            rows.append(
                [
                    f"{_github(f'agents/{name}.md', f'`{name}`')} _(agent)_",
                    _adoc(agent["summary"]),
                    *(f"`{agent['facets'].get(f, '—')}`" for f in facet_names),
                    *("—" for _ in skill_facet_names),
                    _codes(agent["skills"]),
                    "—",
                ]
            )
        for name in b["mods"]:  # a mod declares no facets (navigator, catalogue-model delta)
            rows.append(
                [
                    f"{_github(f'mods/{name}/', f'`{name}`')} _(mod)_",
                    "Claude Code mod",
                    *("—" for _ in all_names),
                    "—",
                    "—",
                ]
            )
        body += [
            f"== {b['name']}",
            "",
            _adoc(b["description"], table=False) + ".",
            "",
            *_table(heads, rows),
        ]
    return "\n".join(
        header
        + body
        + render_type_work_list(bundles, skills)
        + render_by_facet(bundles, skills, agents, facets, skill_facets)
    )


def render_unreleased(wip_skills: dict[str, Skill], wip_agents: list[str]) -> str:
    """Skills and agents listed in no bundle: work in progress, never published
    (rebundle-by-activity D-14). Empty when there are none."""
    if not wip_skills and not wip_agents:
        return ""
    rows = [[f"`{n}`", "skill", _adoc(d["summary"])] for n, d in sorted(wip_skills.items())]
    rows += [[f"`{n}`", "agent", ""] for n in sorted(wip_agents)]
    return "\n".join(
        [
            "== Unreleased (WIP)",
            "",
            "Listed in no bundle: on `develop` only, never in a release or an install.",
            "",
            *_table(["Name", "Kind", "Summary"], rows),
        ]
    )


def generate(repo: Path) -> str:
    bundles, all_skills = collect(repo)
    bundled = {s for b in bundles for s in b["skills"]}
    skills = {n: d for n, d in all_skills.items() if n in bundled}
    agents = collect_agents(repo, bundles, skills)
    facets = load_facets(repo)
    skill_facets = load_skill_facets(repo)
    gaps = facet_gaps(bundles, skills, agents, facets, skill_facets)
    if gaps:
        raise ValueError(f"facet gaps (see {FACETS_FILE}): {gaps}")
    wip_agents = (
        sorted(p.stem for p in (repo / "agents").glob("*.md") if p.stem not in agents)
        if (repo / "agents").exists()
        else []
    )
    wip = render_unreleased({n: d for n, d in all_skills.items() if n not in bundled}, wip_agents)
    out = render(bundles, skills, agents, facets, skill_facets)
    return out + ("\n" + wip if wip else "")


_CONFIDENCE = re.compile(r"\*\*Confidence:\*\*\s*([^\n]+)")
_LEVELS = ("high", "medium", "low")


def _open_points(text: str) -> tuple[str, str]:
    """(the confidence levels named on the Open Points' Confidence line, in order, joined by " / ";
    the first open question). The section ends at the next `## ` heading."""
    section = text.partition("**Open Points:**")[2].split("\n## ", 1)[0]
    m = _CONFIDENCE.search(section)
    if not m:
        return "—", ""
    levels = list(
        dict.fromkeys(w for w in re.findall(r"[a-z]+", m.group(1).lower()) if w in _LEVELS)
    )
    q = re.search(
        r"^- (.+(?:\n[ \t]+\S.*)*)", section[m.end() :], re.MULTILINE
    )  # with wrapped lines
    return " / ".join(levels) or "—", " ".join(q.group(1).split()) if q else ""


_UC_TITLE = re.compile(r"\A# (?P<id>UC-W\d+) (?P<title>.+)")
# What a use case spec states in its body, one pattern per field; a value may wrap.
_UC_BODY = {
    "primary_actor": re.compile(r"\*\*Primary actor:\*\*[ \t]*([^·\s].*?)\s*·"),
    "trigger": re.compile(r"^\*\*Trigger:\*\*[ \t]*(\S.*?)(?=\n\n)", re.MULTILINE | re.DOTALL),
    "success_guarantee": re.compile(
        r"^The catalogue SHALL ensure that (.+?)\.?(?=\n\*\*Level)", re.MULTILINE | re.DOTALL
    ),
}


def _use_case(spec: Path) -> UseCase:
    """One use case: its catalogue.yaml, plus what the generator reads from spec.md."""
    text = spec.read_text(encoding="utf-8")
    title = _UC_TITLE.match(text)
    body = {field: pattern.search(text) for field, pattern in _UC_BODY.items()}
    missing = [field for field, found in {"title": title, **body}.items() if not found]
    if missing or not title:
        raise ValueError(f"{spec.parent.name}/{spec.name}: cannot read {', '.join(missing)}")
    confidence, question = _open_points(text)
    catalogue: UseCase = yaml.safe_load(
        (spec.parent / "catalogue.yaml").read_text(encoding="utf-8")
    )
    stated = {field: " ".join(found[1].split()) for field, found in body.items() if found}
    return {
        **catalogue,
        "id": title["id"],
        "title": title["title"],
        "primary_actor": stated["primary_actor"],
        "trigger": stated["trigger"],
        "success_guarantee": stated["success_guarantee"],
        "file": f"{spec.parent.name}/{spec.name}",
        "confidence": confidence,
        "question": question,
    }


def collect_use_cases(repo: Path) -> list[UseCase]:
    """Every use case under USE_CASES_DIR, one folder each, ordered by UC-W number."""
    ucs = [_use_case(spec) for spec in (repo / USE_CASES_DIR).glob("*/spec.md")]
    return sorted(ucs, key=lambda u: int(u["id"].removeprefix("UC-W")))


def _in_group(audience: str, group: str) -> bool:
    return audience in (group, bundle_gen.EVERY_AUDIENCE)


def _areas(ucs: list[UseCase], facets: dict[str, dict[str, str]]) -> list[str]:
    """The areas in use, in facets.yaml order."""
    return [a for a in facets.get("area", {}) if any(u.get("area") == a for u in ucs)]


_MISSING = "missing"
_PARTIAL = "partial"
_AGENT_KIND = "agent"


def _served_first(u: UseCase, owners: dict[str, Bundle]) -> tuple[str, str] | None:
    """(kind, name) of the first agent that serves the use case, else of its first skill. One that no
    bundle ships cannot be installed, so it does not count."""
    served = u.get("served_by") or {}
    for key, kind in (("agents", _AGENT_KIND), ("skills", "skill")):
        for name in served.get(key) or []:
            if name in owners:
                return kind, name
    return None


def _start_line(u: UseCase, owners: dict[str, Bundle], agents: dict[str, Agent]) -> str:
    """What to start for a use case (D-16); only a lead or a scheduled agent is started by name."""
    first = _served_first(u, owners)
    if u.get("status") == _MISSING or first is None:
        return "not yet available"
    kind, name = first
    bundle = owners[name]["name"]
    mark = " (`partial`)" if u.get("status") == _PARTIAL else ""
    if kind == _AGENT_KIND and agents[name]["type"] in ("lead", "scheduled"):
        return f"`+claude --agent {bundle}:{name}+`{mark}"
    return f"the `{name}` {kind} of `{bundle}`{mark}"


def _view_tables(
    ucs: list[UseCase],
    facets: dict[str, dict[str, str]],
    owners: dict[str, Bundle],
    agents: dict[str, Agent],
) -> list[str]:
    """One table per area of what to ask for: when, what comes back and how to start it."""

    def sentence(u: UseCase, field: Literal["trigger", "success_guarantee"]) -> str:
        text = u[field]
        return _adoc(
            text[:1].upper() + text[1:], base=posixpath.dirname(f"{USE_CASES_DIR}/{u['file']}")
        )

    out: list[str] = []
    for area in _areas(ucs, facets):
        rows = [
            [
                _github(f"{USE_CASES_DIR}/{u['file']}", _adoc(u["title"])),
                sentence(u, "trigger"),
                sentence(u, "success_guarantee"),
                _start_line(u, owners, agents),
            ]
            for u in ucs
            if u.get("area") == area
        ]
        out += [
            f"=== {area}",
            "",
            *_table(["Use case", "When to use it", "What you get", "Start"], rows),
        ]
    return out


def render_use_case_view(
    ucs: list[UseCase],
    facets: dict[str, dict[str, str]],
    bundles: list[Bundle],
    agents: dict[str, Agent],
) -> str:
    """The user's view: by the audience of the bundle that serves each use case, then by area. A use
    case that nothing serves has no audience and is listed after the two groups."""
    owners = {name: b for b in bundles for name in [*b["skills"], *b["agents"]]}

    def audience(u: UseCase) -> str | None:
        first = _served_first(u, owners)
        return owners[first[1]]["audience"] if first else None

    out = [
        "= Use cases",
        "",
        "// GENERATED: by `python -m tools.skill_inventory` (or `make skill-inventory`).",
        f"// DO NOT hand-edit. Source: {USE_CASES_DIR}/*/, bundles.yaml, facets.yaml and the agent files.",
        "// tests/test_skill_inventory.py fails the build if this drifts.",
        "",
        "What you can ask for: when to use it, what you get and what to start. Install the bundle that is "
        f"named first; {_xref('bundles/index', 'the bundle chooser')} lists them. _Start_ names the first agent "
        "that serves the use case, or else its first skill; the "
        f"{_xref('development/use-case-gap-map', 'use case gap map')} lists all of them. `partial` marks a "
        "use case that is only partly served today.",
        "",
    ]
    for group, heading in bundle_gen.AUDIENCE_GROUPS:
        listed = [u for u in ucs if (a := audience(u)) and _in_group(a, group)]
        if listed:
            out += [f"== {heading}", "", *_view_tables(listed, facets, owners, agents)]
    if unserved := [u for u in ucs if audience(u) is None]:
        out += ["== Not yet served", "", *_view_tables(unserved, facets, owners, agents)]
    return "\n".join(out)


def render_gap_map(ucs: list[UseCase], facets: dict[str, dict[str, str]]) -> str:
    """The gap map: a count per area and status, then one table per area in facets.yaml order."""
    areas = _areas(ucs, facets)

    def page(u: UseCase) -> str:
        return _github(f"{USE_CASES_DIR}/{u['file']}", u["id"])

    counts = [
        [
            f"`{a}`",
            *(
                str(sum(1 for u in ucs if u.get("area") == a and u.get("status") == st))
                for st in USE_CASE_STATUSES
            ),
        ]
        for a in areas
    ]
    out = [
        "= Use case gap map",
        "",
        "// GENERATED: by `python -m tools.skill_inventory` (or `make skill-inventory`).",
        f"// DO NOT hand-edit. Source: {USE_CASES_DIR}/*/ (spec.md, catalogue.yaml) and facets.yaml.",
        "// tests/test_skill_inventory.py fails the build if this drifts.",
        "",
        f"{len(ucs)} White use cases in {_github(f'{USE_CASES_DIR}/', f'`+{USE_CASES_DIR}/+`')}, one folder each. "
        "*Status* is `covered` when the agents and skills that serve it do the whole job, "
        "`partial` when they do part of it or a drafted change holds its materials, `missing` when "
        "nothing in the catalogue serves it. *Change* is the follow-on change that closes it.",
        "",
        "== Gap map",
        "",
        *_table(["Area", *USE_CASE_STATUSES], counts),
    ]
    for a in areas:
        rows = []
        for u in (u for u in ucs if u.get("area") == a):
            served = u.get("served_by") or {}
            names = [f"`{n}` _(agent)_" for n in served.get("agents") or []]
            names += [f"`{n}`" for n in served.get("skills") or []]
            change = f"`{u['change']}`" if u.get("change") else "—"
            rows.append(
                [
                    f"{page(u)} {_adoc(u['title'])}",
                    _adoc(u.get("primary_actor", "—")),
                    f"`{u.get('status')}`",
                    ", ".join(names) or "—",
                    change,
                    u.get("confidence", "—"),
                ]
            )
        meaning = facets["area"][a]
        out += [
            f"== {a}",
            "",
            _adoc(meaning[:1].upper() + meaning[1:], table=False) + ".",
            "",
            *_table(
                ["Use case", "Primary actor", "Status", "Served by", "Change", "Confidence"], rows
            ),
        ]
    out += [
        "== What needs the owner",
        "",
        "How sure each use case's text is (its Open Points) and the first question only the owner "
        "can answer. *high*: restates decisions taken; *medium*: extrapolated from the brief and "
        "the catalogue; *low*: a first guess to extend.",
        "",
        *_table(
            ["Use case", "Confidence", "First open question"],
            [[page(u), u.get("confidence", "—"), _adoc(u.get("question") or "—")] for u in ucs],
        ),
    ]
    return "\n".join(out)


def generate_use_cases(repo: Path) -> list[tuple[str, str]]:
    """The two views of the use case files: the user's and the gap map."""
    ucs, facets = collect_use_cases(repo), load_facets(repo)
    bundles, skills = collect(repo)
    return [
        (
            USE_CASES_OUTPUT,
            render_use_case_view(ucs, facets, bundles, collect_agents(repo, bundles, skills)),
        ),
        (GAP_MAP_OUTPUT, render_gap_map(ucs, facets)),
    ]


_MCP_SERVER = "mcp-server"
_WHY = "why"
_BUNDLE_KEY = "bundle"
_INSTALL_TABLE = "external-skills-install"
_DEP_TABLES = {
    "plugins": (
        lambda d: d["kind"] != _MCP_SERVER,
        ("Dependency", "Used by", "Claude install"),
        ("used_by", "claude_install"),
    ),
    "mcp": (
        lambda d: d["kind"] == _MCP_SERVER,
        ("MCP server", "Transport", "Notes"),
        ("transport", "notes"),
    ),
    "mcp-setup": (
        lambda d: d["kind"] == _MCP_SERVER and _WHY in d,
        ("Server", "Why", "Local package or hosted?"),
        ("why", "hosting"),
    ),
    # First cell is the bundle, not the bold name (orchestrate-external-skills D-7).
    "external-skills-claude": (
        lambda d: _BUNDLE_KEY in d,
        ("Bundle", "Skills", "Install"),
        ("bundle", "skills", "claude_install"),
    ),
    # One row per skill of a `bundle` entry, the command naming only that skill (D-10).
    _INSTALL_TABLE: (
        lambda d: _BUNDLE_KEY in d,
        ("Bundle", "Skill", "Install"),
        ("bundle", "skill", "claude_install"),
    ),
}
_INSTALL_SKILLS = re.compile(r"--skill .*?(?= --agent|`|$)")
_DEP_BLOCK = re.compile(
    r"(<!-- GENERATED:dependencies:([a-z-]+) -->\n).*?(<!-- /GENERATED -->)", re.DOTALL
)
_DEP_BLOCK_ADOC = re.compile(
    r"(// GENERATED:dependencies:([a-z-]+)\n).*?(// /GENERATED)", re.DOTALL
)
_INV_BLOCK = re.compile(
    r"(<!-- GENERATED:inventory:activities -->\n).*?(<!-- /GENERATED -->)", re.DOTALL
)


def _install_one_skill(cmd: str, skill: str) -> str:
    """The install command with its `--skill` list replaced by the one skill."""
    return _INSTALL_SKILLS.sub(lambda _m: f"--skill {skill}", cmd, count=1)


def render_dependencies(entries: list[Dependency], table: str, *, adoc: bool = False) -> str:
    """One table of the external dependency register (rebundle-by-activity D-7); cells hold the
    register's Markdown as written, only the name is made bold. `adoc` writes it for a page."""
    keep, heads, fields = _DEP_TABLES[table]
    rows: list[list[str]] = []
    for d in filter(keep, entries):
        if table == _INSTALL_TABLE:
            cmd = str(d.get("claude_install", ""))
            if not _INSTALL_SKILLS.search(cmd):
                raise ValueError(
                    f"dependencies.yaml: '{d['name']}' claude_install has no '--skill'"
                )
            rows += [[d["bundle"], s, _install_one_skill(cmd, s)] for s in d["skills"]]
            continue
        cells = [
            ", ".join(value) if isinstance(value := d.get(f), list) else str(d.get(f, ""))
            for f in fields
        ]
        if not table.startswith("external-skills-"):
            cells.insert(0, f"**{d['name']}**" + (f" ({d['summary']})" if d.get("summary") else ""))
        rows.append(cells)
    if adoc:
        return "\n".join(_table(list(heads), [[_adoc(c) for c in row] for row in rows]))
    return "\n".join(_md_table(list(heads), rows))


def splice_dependencies(text: str, entries: list[Dependency]) -> str:
    """Fill the register tables, in the markup each block's markers are written in."""
    text = _DEP_BLOCK_ADOC.sub(
        lambda m: f"{m[1]}\n{render_dependencies(entries, m[2], adoc=True)}\n{m[3]}", text
    )
    return _DEP_BLOCK.sub(
        lambda m: m.group(1) + render_dependencies(entries, m.group(2)) + m.group(3), text
    )


def _cells(values: list[str]) -> str:
    return "| " + " | ".join(values) + " |"


def _md_table(heads: list[str], rows: list[list[str]]) -> list[str]:
    """A Markdown table, for the targets that stay Markdown (the README and the skills' files)."""
    return [_cells(heads), "|" + "---|" * len(heads), *map(_cells, rows), ""]


def render_activities(activities: list[Activity]) -> str:
    """The activity table of activity-tools.md, from the role inventory (agent-runtime D-7)."""
    lines = [_cells(["Activity", "Agents", "Claude Code", "Fallback"]), "|---|---|---|---|"]
    lines += [
        _cells([a["activity"], ", ".join(a["agents"]), a["use"], a["fallback"]]) for a in activities
    ]
    return "\n".join(lines) + "\n"


_WILDCARD = "*"


def render_roles(roles: dict[str, Role]) -> str:
    """The role table of the agent roles page; an agent that only plays the role is bracketed."""
    rows = []
    for name, r in roles.items():
        agents = list(r["agents"]) + [f"({a})" for a in r.get("played_by") or []]
        tools = ", ".join(
            f"`{t}`" if _WILDCARD in t else t for t in (r.get("tools") or {}).get("allow") or []
        )
        rows.append(
            [
                _adoc(cell)
                for cell in (
                    f"`{name}`",
                    ", ".join(agents),
                    str(r["model"] if r["model"] is not None else "null"),
                    r.get("effort", ""),
                    r["spawn"],
                    r.get("activity", ""),
                    tools,
                    ", ".join(r["bypass"]),
                )
            ]
        )
    return "\n".join(
        _table(
            [
                "Role",
                "Agents (played by)",
                "Model",
                "Effort",
                "Spawn",
                "Activity",
                "Tools allowed",
                "Bypass",
            ],
            rows,
        )
    )


def render_roles_page(inventory: Inventory) -> str:
    return (
        "= Agent roles\n\n"
        "// GENERATED: by `make skill-inventory`. DO NOT hand-edit.\n\n"
        "Each role of the agent runtime: its model, effort, spawn rule, rules activity, tools and the "
        "command families it may run without a warning. This table is rendered from "
        f"`{ROLE_INVENTORY}` by `make skill-inventory`; do not edit it by hand.\n\n"
        + render_roles(inventory["roles"])
        + "\n== Work that is no role\n\n"
        + "\n".join(
            _table(["Work", "Model"], [[f"`{run}`", m] for run, m in inventory["runs"].items()])
        )
        + "\n== The models\n\n"
        "The only models the catalogue chooses. A script that needs a pinned id carries a copy, which "
        "`make bundles` writes.\n\n"
        + "\n".join(
            _table(["Model", "Pinned id"], [[m, i] for m, i in inventory["models"].items()])
        )
    )


def splice_inventory(text: str, inventory: Inventory) -> str:
    return _INV_BLOCK.sub(
        lambda m: m.group(1) + render_activities(inventory["activities"]) + m.group(2), text
    )


def _required(name: str, bundles: dict[str, Bundle]) -> list[str]:
    """The bundles to install before `name`, deepest first; core is implicit and always leads."""
    order: dict[str, None] = {} if name == CORE_BUNDLE else {CORE_BUNDLE: None}

    def visit(node: str) -> None:
        for target in bundles[node]["requires"]:
            visit(target)
            order[target] = None

    visit(name)
    return list(order)


def _bundle_dependencies(bundle: Bundle, entries: list[Dependency]) -> list[Dependency]:
    """The register entries of one bundle: those carrying its `bundle:` field, and, for an entry
    without that field, those whose `used_by` names the bundle or one of its skills or agents."""
    names = [bundle["name"], *bundle["skills"], *bundle["agents"]]
    named = re.compile(rf"(?<![\w-])(?:{'|'.join(map(re.escape, names))})(?![\w-])")
    return [
        d
        for d in entries
        if (
            d["bundle"] == bundle["name"]
            if d.get("bundle")
            else named.search(str(d.get("used_by", "")))
        )
    ]


def _workflows(repo: Path, bundle: Bundle, agents: dict[str, Agent]) -> list[Workflow]:
    """The workflows the bundle's skills host; the lead is the activated lead or scheduled agent
    whose primary skill is the workflow's owner (`repo_lint` `workflow_lead`)."""
    out: list[Workflow] = []
    for skill in bundle["skills"]:
        for path in sorted(
            (repo / SKILLS_DIR / skill / "assets/workflows").glob("*.workflow.json")
        ):
            data = json.loads(path.read_text(encoding="utf-8"))
            leads = [
                a
                for a in (data.get("activate") or {}).get("agents") or []
                if a in agents
                and agents[a]["type"] in ("lead", "scheduled")
                and agents[a]["skills"][:1] == [data.get("owner")]
            ]
            out.append(
                {
                    "title": data["title"],
                    "skill": skill,
                    "leads": leads,
                    "phases": [p["id"] for p in data["phases"]],
                }
            )
    return out


def render_bundle_summary(bundle: Bundle) -> str:
    return (
        f"{_adoc(bundle['description'].rstrip('.'), table=False)}.\n\n"
        f"All bundles: {_xref('bundles/index', 'which one to install')}. "
        f"Terms: {_xref('bundles/glossary', 'glossary')}.\n"
    )


# What a bundle page's install block says beyond the register, keyed by bundle.
_INSTALL_NOTES = {
    "meaningfy-architecture": "[`meaningfy-building`](../meaningfy-building/README.md) is optional, for keeping "
    "decision records: they need a repository scaffolded by its `project-setup` skill. "
    'Install it too for that, then ask Claude Code to *"scaffold a repo"*.',
    "meaningfy-sales": "Google Workspace and Odoo serve the sales agent; "
    "[writing your first proposal](#write-your-first-proposal) needs no Odoo connection.",
}
# What a bundle can use without requiring it, shown in both bundle tables.
_OPTIONAL_NEEDS = {
    "meaningfy-architecture": "optional: `meaningfy-building`, to keep decision records"
}


def _needs(name: str, bundle: Bundle) -> str:
    optional = _OPTIONAL_NEEDS.get(name)
    required = _codes(bundle["requires"])
    if not optional:
        return required
    return f"{required}; {optional}" if bundle["requires"] else optional


def _dep_name(entry: Dependency) -> str:
    return f"{entry['name']}{' (optional)' if entry.get('optional') else ''}"


_NPX_SKILLS = "npx skills@"


def render_bundle_install(
    name: str, bundles: dict[str, Bundle], marketplace: str, entries: list[Dependency]
) -> str:
    """The install section of one bundle page: the bundles first, then its external dependencies."""
    bundle = bundles[name]
    required = _required(name, bundles)
    needs = ", ".join(_xref(f"bundles/{r}/index", f"`{r}`") for r in required)
    out = [
        "== Install",
        "",
        f"Also needs {needs}." if required else "Needs no other bundle.",
        "",
        "First check that Node is on `PATH` (`+node --version+`): the hooks of `meaningfy-core` run on it, and "
        "without it they do not run. 23.6 or later covers every bundle.",
        "",
        "In Claude Code:",
        "",
        "----",
        "/plugin marketplace add meaningfy-ws/skillery#releases",
        *[f"/plugin install {b}@{marketplace}" for b in [*required, name]],
        "----",
        "",
    ]
    dependencies = _bundle_dependencies(bundle, entries)
    inherited = [d for d in entries if d.get("bundle") in required]
    if any(_NPX_SKILLS in str(d.get("claude_install")) for d in [*dependencies, *inherited]):
        out += [
            "The `npx` commands below are typed in a terminal and need Node 22.20 or later (npm `engines`); "
            "`+DO_NOT_TRACK=1+` is POSIX-shell syntax, so in PowerShell set the variable first.",
            "",
        ]
    if dependencies:
        out += ["=== External dependencies", ""]
        out += _dependency_tables(dependencies)
    if inherited:
        out += ["=== External skills of the bundles it needs", ""]
        out += _table(["Dependency", "What it is", "Install"], _dependency_rows(inherited))
    if note := _INSTALL_NOTES.get(name):
        out += [_adoc(note, table=False, base=f"{BUNDLES_DIR}/{name}"), ""]
    return "\n".join(out)


def render_bundle_verify() -> str:
    """Its own block, placed after the page's last install command."""
    return (
        "== Verify\n\nAfter every command above, verify the install: "
        "xref:environment/setup.adoc#step-6-verify[`setup.adoc`, Step 6].\n"
    )


def _dependency_rows(dependencies: list[Dependency]) -> list[list[str]]:
    return [
        [
            f"*{d['name']}*{' (optional)' if d.get('optional') else ''}",
            _adoc(str(d.get("summary") or "—")),
            _adoc(str(d.get("claude_install") or "—")),
        ]
        for d in dependencies
    ]


def _dependency_tables(dependencies: list[Dependency]) -> list[str]:
    """One table per group of who installs what; a page with required ones only needs no heading."""
    groups: dict[str, list[Dependency]] = {
        "Required": [],
        "Optional": [],
        "Installed by a project's own commands": [],
    }
    for d in dependencies:
        title = (
            "Optional"
            if d.get("optional")
            else "Installed by a project's own commands"
            if d.get("per_project")
            else "Required"
        )
        groups[title].append(d)
    filled = {title: rows for title, rows in groups.items() if rows}
    out: list[str] = []
    for title, rows in filled.items():
        if list(filled) != ["Required"]:
            out += [f"==== {title}", ""]
        out += _table(["Dependency", "What it is", "Install"], _dependency_rows(rows))
    return out


def render_bundle_reference(
    bundle: Bundle, skills: dict[str, Skill], agents: dict[str, Agent], workflows: list[Workflow]
) -> str:
    """What one bundle holds; a section with nothing to list is omitted."""
    out: list[str] = []
    if listed := [s for s in bundle["skills"] if s in skills]:
        out += [
            "== Skills",
            "",
            "A *typed only* skill runs when you type its name; the agent never "
            "starts it on its own.",
            "",
        ]
        out += _table(
            ["Skill", "What it does", "Typed only"],
            [
                [
                    _github(f"skills/{s}/SKILL.md", f"`{s}`"),
                    _adoc(skills[s]["summary"]),
                    "yes" if skills[s]["typed_only"] else "—",
                ]
                for s in listed
            ],
        )
    if bundle["agents"]:
        out += ["== Agents", ""]
        out += _table(
            ["Agent", "Type", "What it does"],
            [
                [
                    _github(f"agents/{a}.md", f"`{a}`"),
                    f"`{agents[a]['type'] or '—'}`",
                    _adoc(agents[a]["summary"]),
                ]
                for a in bundle["agents"]
            ],
        )
    if workflows:
        out += ["== Workflows", ""]
        out += _table(
            ["Workflow", "Skill", "Lead", "Phases"],
            [
                [
                    _adoc(w["title"]),
                    _github(f"skills/{w['skill']}/SKILL.md", f"`{w['skill']}`"),
                    _codes(w["leads"]),
                    " → ".join(w["phases"]),
                ]
                for w in workflows
            ],
        )
    if bundle["mods"]:
        out += (
            ["== Mods", ""]
            + [f"* {_github(f'mods/{m}/', f'`{m}`')}" for m in bundle["mods"]]
            + [""]
        )
    return "\n".join(out)


def render_chooser(bundles: dict[str, Bundle], entries: list[Dependency]) -> str:
    def rows(group: dict[str, Bundle]) -> list[list[str]]:
        return [
            [
                _xref(f"bundles/{n}/index", f"`{n}`"),
                _adoc(f"{b['description'].rstrip('.')}."),
                _adoc(_needs(n, {**b, "requires": _required(n, bundles)})),
                _adoc(", ".join(map(_dep_name, _bundle_dependencies(b, entries))) or "—"),
            ]
            for n, b in group.items()
        ]

    heads = ["Bundle", "What it holds", "Also needs", "External dependencies"]
    return "\n".join(
        [
            "= Bundles",
            "",
            "// GENERATED: by `make skill-inventory`. DO NOT hand-edit. Source: bundles.yaml and",
            "// dependencies.yaml.",
            "",
            f"Install `{CORE_BUNDLE}` and the bundles for your role. Each name opens the bundle's page.",
            "",
            *(
                line
                for heading, group in _by_audience(bundles)
                for line in (f"== {heading}", "", *_table(heads, rows(group)))
            ),
            "== Requirements",
            "",
            f"An arrow is _requires_. Every bundle also requires `{CORE_BUNDLE}`, which is never drawn.",
            "",
            render_requirements(list(bundles.values())),
            "",
        ]
    )


def render_bundle_table(bundles: dict[str, Bundle], skills: dict[str, Skill]) -> str:
    """The README's table of bundles; *(workflow)* marks a skill that hosts a workflow."""

    def holds(bundle: Bundle) -> str:
        names = [
            f"`{s}` *(workflow)*" if skills[s]["workflow"] else f"`{s}`"
            for s in bundle["skills"]
            if s in skills
        ]
        return " · ".join(names) or ", ".join(f"the `{m}` mod" for m in bundle["mods"]) or "—"

    rows = [
        [
            f"[**{n}**]({BUNDLES_DIR}/{n}/index.adoc)",
            holds(b),
            f"{b['description'].rstrip('.')}.",
            _needs(n, {**b, "requires": _required(n, bundles)}),
        ]
        for n, b in bundles.items()
    ]
    return "\n".join(_md_table(["Bundle", "Skills", "What it holds", "Also needs"], rows))


def render_home_roles(bundles: dict[str, Bundle]) -> str:
    """The docs home page's role list: each bundle with its description up to the first colon and
    the bundles it requires. A bundle of mods only is no role and its head says too little, so it
    reads up to the first comma and says so."""

    def line(bundle: Bundle) -> str:
        mod_only = bundle["mods"] and not bundle["skills"]
        head = bundle["description"].split("," if mod_only else ":")[0].rstrip(".")
        needs = f" (also needs {_codes(bundle['requires'])})" if bundle["requires"] else ""
        return _adoc(f"{head}{' (not a role)' if mod_only else ''}{needs}", table=False)

    return "\n".join(
        f".{heading}\n"
        + "".join(
            f"* {_xref(f'bundles/{n}/index', f'`{n}`')}: {line(b)}\n" for n, b in group.items()
        )
        for heading, group in _by_audience(bundles)
    )


def _by_audience(bundles: dict[str, Bundle]) -> list[tuple[str, dict[str, Bundle]]]:
    """(heading, bundles of that reader) for each group that has one."""
    groups = [
        (heading, {n: b for n, b in bundles.items() if _in_group(b["audience"], group)})
        for group, heading in bundle_gen.AUDIENCE_GROUPS
    ]
    return [(heading, members) for heading, members in groups if members]


def render_workflow(phases: list[str]) -> str:
    """The phases of one workflow in the order its file lists them."""
    nodes = [f'n{i}["{phase}"]' for i, phase in enumerate(phases)]
    edges = [f"  {a} --> {b}" for a, b in zip(nodes, nodes[1:], strict=False)]
    return _mermaid(["flowchart LR", *(edges or [f"  {nodes[0]}"])])


def render_practice_catalogue(
    bundles: dict[str, Bundle], agents: dict[str, Agent], workflows: dict[str, list[Workflow]]
) -> str:
    """Every workflow and agent across bundles, for the practice page."""

    def page(name: str) -> str:
        return _xref(f"bundles/{name}/index", f"`{name}`")

    flows = [
        [
            _adoc(w["title"]),
            page(n),
            _github(f"skills/{w['skill']}/SKILL.md", f"`{w['skill']}`"),
            _codes(w["leads"]),
            " → ".join(w["phases"]),
        ]
        for n in bundles
        for w in workflows[n]
    ]
    workers = [
        [
            _github(f"agents/{a}.md", f"`{a}`"),
            page(n),
            f"`{agents[a]['type'] or '—'}`",
            _adoc(agents[a]["summary"]),
        ]
        for n, b in bundles.items()
        for a in b["agents"]
    ]
    diagrams = [
        line
        for n in bundles
        for w in workflows[n]
        for line in (
            f"=== {_adoc(w['title'], table=False)} workflow",
            "",
            render_workflow(w["phases"]),
            "",
        )
    ]
    return "\n".join(
        [
            "== Workflows",
            "",
            *_table(["Workflow", "Bundle", "Skill", "Lead", "Phases"], flows),
            *diagrams,
            "== Agents",
            "",
            *_table(["Agent", "Bundle", "Type", "What it does"], workers),
        ]
    )


_BUNDLE_BLOCK = r"(<!-- GENERATED:bundle:{} -->\n).*?(<!-- /GENERATED -->)"
_BUNDLE_BLOCK_ADOC = r"(// GENERATED:bundle:{}\n).*?(// /GENERATED)"


def _fill_block(pattern: str, body: str, text: str) -> tuple[str, int]:
    """`text` with `body` between the markers `pattern` finds, and how many blocks were filled."""
    return re.subn(pattern, lambda m: m.group(1) + body + m.group(2), text, flags=re.DOTALL)


def _splice_bundle_page(rel: str, text: str, blocks: dict[str, str]) -> str:
    adoc = rel.endswith(".adoc")
    for key, body in blocks.items():
        pattern = _BUNDLE_BLOCK_ADOC if adoc else _BUNDLE_BLOCK
        if adoc:  # a blank line on each side keeps the comment markers apart from the block
            body = "\n" + body.strip("\n") + "\n\n"
        text, found = _fill_block(pattern.format(key), body, text)
        if found != 1:
            raise ValueError(f"{rel}: needs exactly one GENERATED:bundle:{key} block")
    return text


def render_sales_setup(repo: Path) -> dict[str, str]:
    """The blocks of the sales setup page: the reader of an installed bundle cannot open skill files."""
    skill = repo / SALES_SKILL
    config = (skill / "references/configuration.md").read_text(encoding="utf-8")
    halt = re.search(r"Every run reads it first\..*?(?=\n\n)", config, re.DOTALL)
    table = re.search(r"^\| Key \|.*?(?=\n\n)", config, re.DOTALL | re.MULTILINE)
    if not (halt and table):
        raise ValueError(
            f"{SALES_SKILL}/references/configuration.md: needs the HALT rule and the key table"
        )

    def fenced(name: str, language: str) -> str:
        return f"[,{language}]\n----\n{(skill / 'assets' / name).read_text(encoding='utf-8')}----\n"

    cells = [
        [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
        for line in table[0].splitlines()
    ]
    heads, rows = cells[0], cells[2:]  # the second line is Markdown's delimiter
    keys = "\n".join(_table(heads, [[_adoc(c) for c in row] for row in rows]))
    return {
        "sales-config": f"{_adoc(halt[0], table=False)}\n\n{keys}\n{fenced('sales-config.example.yaml', 'yaml')}",
        "offer-catalogue": fenced("offer-catalogue.example.md", "markdown"),
    }


def _bundle_skeleton(name: str) -> str:
    return f"= {name}\n\n" + "\n".join(
        f"// GENERATED:bundle:{key}\n// /GENERATED\n"
        for key in ("summary", "install", "verify", "reference")
    )


def _bundle_outputs(repo: Path) -> list[tuple[str, str]]:
    """The chooser and one page per bundle. A page keeps its hand-written text; a missing page is
    expected from the skeleton, so the drift gate fails a bundle without one."""
    bundles = {b["name"]: b for b in _bundles(repo)}
    skills = collect(repo)[1]
    agents = collect_agents(repo, list(bundles.values()), skills)
    register = repo / DEPENDENCIES_FILE
    entries = (
        (yaml.safe_load(register.read_text(encoding="utf-8")) or []) if register.exists() else []
    )
    marketplace = bundle_gen.load(repo)["name"]
    outs = [(f"{BUNDLES_DIR}/index.adoc", render_chooser(bundles, entries))]
    workflows = {name: _workflows(repo, bundle, agents) for name, bundle in bundles.items()}
    for name, bundle in bundles.items():
        rel = f"{BUNDLES_DIR}/{name}/index.adoc"
        text = (
            (repo / rel).read_text(encoding="utf-8")
            if (repo / rel).exists()
            else _bundle_skeleton(name)
        )
        outs.append(
            (
                rel,
                _splice_bundle_page(
                    rel,
                    text,
                    {
                        "summary": render_bundle_summary(bundle),
                        "install": render_bundle_install(name, bundles, marketplace, entries),
                        "verify": render_bundle_verify(),
                        "reference": render_bundle_reference(
                            bundle, skills, agents, workflows[name]
                        ),
                    },
                ),
            )
        )
    spliced: tuple[tuple[str, str, Callable[[], str]], ...] = (
        ("README.md", "table", lambda: render_bundle_table(bundles, skills)),
        (HOME_PAGE, "roles", lambda: render_home_roles(bundles)),
        (PRACTICE_PAGE, "catalogue", lambda: render_practice_catalogue(bundles, agents, workflows)),
    )
    for rel, key, render_block in spliced:
        if (repo / rel).exists():
            outs.append(
                (
                    rel,
                    _splice_bundle_page(
                        rel, (repo / rel).read_text(encoding="utf-8"), {key: render_block()}
                    ),
                )
            )
    if (repo / SALES_PAGE).exists():
        outs.append(
            (
                SALES_PAGE,
                _splice_bundle_page(
                    SALES_PAGE,
                    (repo / SALES_PAGE).read_text(encoding="utf-8"),
                    render_sales_setup(repo),
                ),
            )
        )
    return outs


def _nav_entry(page: Path, root: Path, depth: int, module: str) -> str:
    return f"{'*' * depth} {_xref(module + page.relative_to(root).with_suffix('').as_posix(), '')}"


def _nav_folder(
    folder: Path,
    root: Path,
    depth: int,
    module: str = "",
    groups: tuple[tuple[str, tuple[str, ...]], ...] = (),
) -> list[str]:
    """A folder of pages: its index page, or else its name, over its own pages, then its folders.
    `groups` lists folders under a heading each; a folder may be in several."""
    index = folder / "index.adoc"
    name = re.sub(r"^ai-", "AI ", folder.name).replace("-", " ")
    out = [
        _nav_entry(index, root, depth, module)
        if index.is_file()
        else f"{'*' * depth} {name[:1].upper()}{name[1:]}"
    ]
    pages = [p for p in sorted(folder.glob("*.adoc")) if p != index]
    out += [_nav_entry(p, root, depth + 1, module) for p in pages]
    subs = sorted(p for p in folder.iterdir() if p.is_dir() and any(p.rglob("*.adoc")))
    for heading, members in groups:
        if grouped := [s for s in subs if s.name in members]:
            out.append(f"{'*' * (depth + 1)} {heading}")
            for sub in grouped:
                out += _nav_folder(sub, root, depth + 2, module)
    for sub in subs:
        if not any(sub.name in members for _, members in groups):
            out += _nav_folder(sub, root, depth + 1, module)
    return out


_BUNDLES_SECTION = "bundles"


def render_nav(repo: Path) -> str:
    """The site menu, from the page tree (D-10): the home page, the sections of NAV_SECTIONS and any new
    folder, the other top pages, the architecture, then the use cases, whose pages the build lists after."""
    root = repo / PAGES_DIR
    home, use_cases = root / "index.adoc", repo / USE_CASES_OUTPUT
    bundles = (
        {b["name"]: b for b in _bundles(repo)} if (repo / bundle_gen.BUNDLES_FILE).is_file() else {}
    )
    audiences = tuple((heading, tuple(members)) for heading, members in _by_audience(bundles))
    folders = sorted(
        (
            p.name
            for p in root.iterdir()
            if p.is_dir() and p != use_cases.parent and any(p.rglob("*.adoc"))
        ),
        key=lambda n: (NAV_SECTIONS.index(n) if n in NAV_SECTIONS else len(NAV_SECTIONS), n),
    )
    out = [
        "// GENERATED: by `make skill-inventory` from the page tree. DO NOT hand-edit.",
        _nav_entry(home, root, 1, ""),
    ]
    for name in folders:
        out += _nav_folder(
            root / name, root, 1, groups=audiences if name == _BUNDLES_SECTION else ()
        )
    out += [
        _nav_entry(p, root, 1, "")
        for p in sorted(root.glob("*.adoc"))
        if p not in (home, use_cases)
    ]
    architecture = repo / ARCHITECTURE_PAGES_DIR
    if architecture.is_dir():
        out += _nav_folder(architecture, architecture, 1, "architecture:")
    if use_cases.is_file():
        out += _nav_folder(use_cases.parent, root, 1)
    return "\n".join(out) + "\n"


def drift_errors(repo: Path) -> list[str]:
    out = []
    for rel, expected in _outputs(repo):
        actual_path = repo / rel
        if not actual_path.exists():
            out.append(f"missing generated file: {rel}")
        elif actual_path.read_text(encoding="utf-8") != expected:
            out.append(f"{rel} is stale — regenerate with `make skill-inventory`")
    return out


def _outputs(repo: Path) -> list[tuple[str, str]]:
    outs = [(OUTPUT, generate(repo))]
    if (repo / BUNDLES_DIR).exists():
        outs += _bundle_outputs(repo)
    if (repo / USE_CASES_DIR).exists():
        outs += generate_use_cases(repo)
    if (repo / DEPENDENCIES_FILE).exists():
        entries = yaml.safe_load((repo / DEPENDENCIES_FILE).read_text(encoding="utf-8")) or []
        outs += [
            (rel, splice_dependencies((repo / rel).read_text(encoding="utf-8"), entries))
            for rel in DEPENDENCY_DOCS
            if (repo / rel).exists()
        ]
    if (repo / ROLE_INVENTORY).exists():
        inventory = json.loads((repo / ROLE_INVENTORY).read_text(encoding="utf-8"))
        outs.append((ROLES_DOC, render_roles_page(inventory)))
        if (repo / ACTIVITY_DOC).exists():
            outs.append(
                (
                    ACTIVITY_DOC,
                    splice_inventory((repo / ACTIVITY_DOC).read_text(encoding="utf-8"), inventory),
                )
            )
    if (repo / HOME_PAGE).is_file():  # no home page, no site, no menu
        outs.append((NAV_OUTPUT, render_nav(repo)))
    return outs


def main() -> None:
    repo = Path(__file__).resolve().parents[1]
    (repo / BUNDLES_DIR).mkdir(parents=True, exist_ok=True)
    for rel, text in _outputs(repo):
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (repo / rel).write_text(text, encoding="utf-8")
        print(f"wrote {rel}")


if __name__ == "__main__":
    main()

"""Render and gate everything derived from ``bundles.yaml`` (single-source-distribution D2–D6).

``load`` is the only parser and validator of ``bundles.yaml`` in Python (cross-EPIC contract
item 2); ``repo_lint`` and ``skill_inventory`` derive from it. ``agent_frontmatter`` is the only
agent-frontmatter parser: strict, with no fallback.
"""

from __future__ import annotations

import json
import os
import re
import shutil
from collections.abc import Callable
from fnmatch import fnmatch
from pathlib import Path
from typing import NamedTuple, TypedDict

import yaml

from tools import setup_manifest

BUNDLES_FILE = "bundles.yaml"
BUNDLES_DIR = "bundles"
MARKETPLACE = ".claude-plugin/marketplace.json"
MODEL_ALIASES = ("fable", "opus", "sonnet", "haiku")
AGENT_TYPES = ("delegated", "lead", "scheduled")
PACKAGE_JSON = "package.json"
VERSION_FILE = "VERSION"
# The fourth rendered file: the project Makefile template pins the shared checks at this release.
PROJECT_MAKEFILE = "skills/project-setup/assets/templates/root/Makefile.tmpl"
_QUALITY_PIN = re.compile(r"^(QUALITY_VERSION\s*=\s*)\S*$", re.MULTILINE)
# The one place that states a model (SK-12). What cannot read it at run time carries a copy, written here.
ROLE_INVENTORY = "skills/guardrails/assets/role-inventory.json"
_CLASSIFIER = "skills/concept-classification"


class ModelPin(NamedTuple):
    """One copy of a model in a file: `line` captures the text before it, then the model."""

    path: str
    line: re.Pattern[str]
    run: str  # the key of the inventory's `runs`
    full_id: bool  # the pinned id, or else the alias


MODEL_PINS = (
    ModelPin(
        f"{_CLASSIFIER}/scripts/classifier/domain/settings.py",
        re.compile(r'^(DEFAULT_MODEL = ")([^"]*)', re.MULTILINE),
        "classification",
        full_id=False,
    ),
    ModelPin(
        f"{_CLASSIFIER}/scripts/classifier/domain/settings.py",
        re.compile(r'^(DEFAULT_SECOND_MODEL = ")([^"]*)', re.MULTILINE),
        "classification-second-look",
        full_id=False,
    ),
    ModelPin(
        f"{_CLASSIFIER}/assets/examples/settings.yaml",
        re.compile(r"^(model: )(\S*)", re.MULTILINE),
        "classification",
        full_id=False,
    ),
    ModelPin(
        f"{_CLASSIFIER}/assets/examples/settings.yaml",
        re.compile(r"^(second_look_model: )(\S*)", re.MULTILINE),
        "classification-second-look",
        full_id=False,
    ),
    ModelPin(
        "skills/epic-delivery/scripts/lead-automation.py",
        re.compile(r'("--model", default=")([^"]*)'),
        "roadmap-lead",
        full_id=True,
    ),
    ModelPin(
        ".github/workflows/plugin-eval.yml",
        re.compile(r"^(\s+default: )(claude-\S*)", re.MULTILINE),
        "catalogue-eval",
        full_id=True,
    ),
)
AGENT_MODEL = re.compile(r"^(model: *)(\S*)", re.MULTILINE)
SKILLS_DIR = "skills"
AGENTS_DIR = "agents"
MODS_DIR = "mods"
MOD_HOOKS, MOD_TYPES, MOD_CONFIG, MOD_REGISTER = (
    "hooks.json",
    "types.d.ts",
    "config.json",
    "register.tsx",
)
MOD_FILES = (MOD_HOOKS, MOD_TYPES, MOD_CONFIG, MOD_REGISTER)
MOD_MODULES_KEY = "modules"  # in hooks.json: marks an engine-modules mod, which needs all MOD_FILES
# Data a modules mod reads under ${plugin root}/data/ (navigator design §2): skill assets, never copied.
# shortcut: every modules mod gets the same data; make it a per-mod map when a second one differs.
MOD_DATA = (
    ("workflows", "*/assets/workflows/*.workflow.json"),
    ("", "guardrails/assets/session-thresholds.json"),
    ("", "guardrails/assets/role-inventory.json"),
)
# bundles/ holds symlinks into skills/ and agents/ plus one plugin.json per bundle: claude.ai's
# marketplace sync needs the plugin.json (fix-desktop-marketplace-install).
# Never copied or compared: caches made by running scripts, a mod's unit tests (they do not ship), and
# dotfiles, so a local .env or .npmrc never reaches the committed bundles/ tree, and `fixtures` folders
# (recorded transcripts a mod's tests read; they do not ship).
_NOT_COPIED = ("__pycache__", "*.pyc", "*.test.ts", "*.test.mjs", ".*", "fixtures")
# Written by Claude Code into a plugin loaded with --plugin-dir (editor types); git-ignored, not ours.
_ENGINE_DEV = (".claude-plugin/types", "tsconfig.json")
PLUGIN_AUTHOR = {"name": "Meaningfy"}
# Claude's marketplace sync warns above it: "Plugin description must be at most 500 characters."
DESCRIPTION_LIMIT = 500
# The bundle every other bundle depends on (workflow-contract D-15); skill_inventory would be a cycle.
CORE_BUNDLE = "meaningfy-core"
SCHEMA_COPY = (
    "openspec/schemas/meaningfy",
    "../../skills/project-setup/assets/openspec-schema/meaningfy",
)

_TOP_KEYS = ("name", "owner", "description", "bundles")
_OWNER_KEYS = ("name", "email")
_BUNDLE_KEYS = ("name", "description", "audience", "skills", "agents")
# Who a bundle is for: the two readers the site's lists are grouped for, each with its heading, or both.
AUDIENCE_GROUPS = (("technical", "Technical"), ("business", "Business and operations"))
EVERY_AUDIENCE = "all"
AUDIENCES = (*(group for group, _ in AUDIENCE_GROUPS), EVERY_AUDIENCE)
_REQUIRES = "requires"
_MODS = "mods"
_BUNDLE_OPTIONAL_KEYS = (
    _REQUIRES,
    _MODS,
)  # define-catalogue-model D-6; mods: navigator DD-4/DD-5
_KEBAB = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_FRONTMATTER = re.compile(r"^---\n(.*?)\n---\n?(.*)$", re.DOTALL)
_STALE = "is stale — run make bundles"
_NEWLINE = "\n"
_NODE_MODULES = "node_modules"


class _ListedBundle(TypedDict):
    name: str
    description: str
    audience: str
    skills: list[str]
    agents: list[str]


class Bundle(_ListedBundle, total=False):
    """One bundle of bundles.yaml, validated by `load`."""

    requires: list[str]
    mods: list[str]


class Owner(TypedDict):
    name: str
    email: str


class Catalogue(TypedDict):
    """bundles.yaml, validated by `load`."""

    name: str
    owner: Owner
    description: str
    bundles: list[Bundle]


class AgentFrontmatter(TypedDict, total=False):
    """The frontmatter of an agent file; `repo_lint` checks it against the agent schema."""

    name: str
    description: str
    type: str
    model: str
    color: str
    effort: str
    tools: list[str]
    disallowedTools: list[str]
    skills: list[str]
    metadata: dict[str, object]


class _Manifest(TypedDict, total=False):
    """A bundle's plugin.json."""

    name: str
    version: str
    description: str
    author: dict[str, str]
    dependencies: list[str]
    hooks: list[str]
    types: str
    userConfig: dict[str, object]


class _Versioned(TypedDict, total=False):
    """What `_version_errors` reads of the marketplace file and of package.json."""

    version: str
    metadata: dict[str, str]


# ------------------------------------------------------------------ read
def version(repo: Path) -> str:
    return (repo / VERSION_FILE).read_text(encoding="utf-8").strip()


def _exact_keys(
    obj: object, keys: tuple[str, ...], where: str, optional: tuple[str, ...] = ()
) -> None:
    if not isinstance(obj, dict):
        raise ValueError(f"{BUNDLES_FILE}: {where} must be a mapping")
    unknown = [k for k in obj if k not in keys and k not in optional]
    missing = [k for k in keys if k not in obj]
    if unknown:
        raise ValueError(
            f"{BUNDLES_FILE}: {where} has unknown key(s) {', '.join(map(str, unknown))}"
        )
    if missing:
        raise ValueError(f"{BUNDLES_FILE}: {where} is missing key(s) {', '.join(missing)}")


def _str_list(value: object, key: str, where: str) -> list[str]:
    """A list of kebab-case names: each one becomes a path segment, so nothing else is allowed."""
    if not isinstance(value, list):
        raise ValueError(f"{BUNDLES_FILE}: {where} key '{key}' must be a list of names")
    bad = [v for v in value if not isinstance(v, str) or not _KEBAB.match(v)]
    if bad:
        raise ValueError(
            f"{BUNDLES_FILE}: {where} key '{key}' has non-kebab-case name(s) "
            f"{', '.join(map(str, bad))}"
        )
    return value


def _bundle(raw: dict[str, object], index: int, seen: set[str]) -> Bundle:
    _exact_keys(raw, _BUNDLE_KEYS, f"bundle #{index + 1}", optional=_BUNDLE_OPTIONAL_KEYS)
    name = raw["name"]
    where = f"bundle '{name}'"
    if not isinstance(name, str) or not _KEBAB.match(name):
        raise ValueError(f"{BUNDLES_FILE}: {where} key 'name' must be kebab-case")
    if name in seen:
        raise ValueError(f"{BUNDLES_FILE}: duplicate bundle name '{name}'")
    seen.add(name)
    desc = raw["description"]
    if not isinstance(desc, str) or not desc.strip() or _NEWLINE in desc:
        raise ValueError(f"{BUNDLES_FILE}: {where} key 'description' must be one non-empty line")
    if len(desc) > DESCRIPTION_LIMIT:
        raise ValueError(
            f"{BUNDLES_FILE}: {where} key 'description' is {len(desc)} characters; "
            f"Claude's marketplace sync allows at most {DESCRIPTION_LIMIT}"
        )
    audience = raw["audience"]
    if audience not in AUDIENCES:
        raise ValueError(
            f"{BUNDLES_FILE}: {where} has audience '{audience}', not one of {', '.join(AUDIENCES)}"
        )
    out: Bundle = {
        "name": name,
        "description": desc,
        "audience": audience,
        "skills": _str_list(raw["skills"], "skills", where),
        "agents": _str_list(raw["agents"], "agents", where),
    }
    if _REQUIRES in raw:
        out["requires"] = _str_list(raw["requires"], "requires", where)
    if _MODS in raw:
        out["mods"] = _str_list(raw["mods"], "mods", where)
    return out


def _check_mods(repo: Path, bundles: list[Bundle]) -> None:
    """A mod is in exactly one bundle and its folder holds the four files (navigator DD-5);
    a bundle holds several plain mods but at most one modules mod (rules-first-memory D-7)."""
    owner: dict[str, str] = {}
    for b in bundles:
        modules_mods: list[str] = []
        for m in b.get("mods", []):
            if m in owner:
                raise ValueError(
                    f"{BUNDLES_FILE}: mod '{m}' is in bundles '{owner[m]}' and '{b['name']}'"
                )
            owner[m] = b["name"]
            is_modules = _is_modules_mod(repo, m)
            if is_modules:
                modules_mods.append(m)
            required = MOD_FILES if is_modules else (MOD_HOOKS,)
            missing = [f for f in required if not (repo / MODS_DIR / m / f).is_file()]
            if missing:
                raise ValueError(
                    f"{BUNDLES_FILE}: mod '{m}' of bundle '{b['name']}' is missing "
                    f"{MODS_DIR}/{m}/{', '.join(missing)}"
                )
            links = [p for p in (repo / MODS_DIR / m).rglob("*") if p.is_symlink()]
            if links:  # a copy would follow it and commit what it points to
                raise ValueError(
                    f"mod '{m}': {links[0].relative_to(repo)} is a symlink; a mod holds only real files"
                )
            if (repo / MODS_DIR / m / MOD_CONFIG).is_file():
                _mod_config(repo, m)
        if len(modules_mods) > 1:
            names = ", ".join(f"'{n}'" for n in modules_mods[:-1]) + f" and '{modules_mods[-1]}'"
            raise ValueError(
                f"{BUNDLES_FILE}: bundle '{b['name']}' lists modules mods {names}; "
                "a bundle holds at most one modules mod"
            )


def _is_modules_mod(repo: Path, mod: str) -> bool:
    """An engine-modules mod: its hooks.json names `modules`. Otherwise it is plain command hooks.
    A missing hooks.json is False (reported as missing); a malformed one is an error naming it."""
    rel = f"{MODS_DIR}/{mod}/{MOD_HOOKS}"
    try:
        hooks = json.loads((repo / rel).read_text(encoding="utf-8"))
    except OSError:
        return False
    except json.JSONDecodeError as exc:
        raise ValueError(f"{rel}: cannot be read as JSON ({str(exc).splitlines()[0]})") from exc
    if not isinstance(hooks, dict):
        raise ValueError(f"{rel}: must be a JSON object")
    return MOD_MODULES_KEY in hooks


def _mod_config(repo: Path, mod: str) -> dict[str, object]:
    """mods/<m>/config.json, the bundle's userConfig: a JSON object of option definitions."""
    rel = f"{MODS_DIR}/{mod}/{MOD_CONFIG}"
    try:
        config = json.loads((repo / rel).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{rel}: cannot be read as JSON ({str(exc).splitlines()[0]})") from exc
    if not isinstance(config, dict):
        raise ValueError(f"{rel}: must be a JSON object of option definitions")
    return config


def load(repo: Path) -> Catalogue:
    """Parse and validate bundles.yaml (design.md D2). Raises ValueError naming key and bundle."""
    try:
        doc = yaml.safe_load((repo / BUNDLES_FILE).read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise ValueError(
            f"{BUNDLES_FILE}: cannot be read as YAML ({str(exc).splitlines()[0]})"
        ) from exc
    _exact_keys(doc, _TOP_KEYS, "the top level")
    _exact_keys(doc["owner"], _OWNER_KEYS, "key 'owner'")
    if not isinstance(doc["bundles"], list):
        raise ValueError(f"{BUNDLES_FILE}: key 'bundles' must be a list")
    seen: set[str] = set()
    bundles = [_bundle(b, i, seen) for i, b in enumerate(doc["bundles"])]
    _check_mods(repo, bundles)
    return {
        "name": doc["name"],
        "owner": {"name": doc["owner"]["name"], "email": doc["owner"]["email"]},
        "description": doc["description"],
        "bundles": bundles,
    }


def agent_frontmatter(repo: Path, stem: str) -> tuple[AgentFrontmatter, str]:
    """Strictly parse agents/<stem>.md frontmatter (no fallback) and check its model alias."""
    path = repo / AGENTS_DIR / f"{stem}.md"
    if not path.exists():
        raise ValueError(f"agent '{stem}': {AGENTS_DIR}/{stem}.md does not exist")
    m = _FRONTMATTER.match(path.read_text(encoding="utf-8"))
    try:
        fm: AgentFrontmatter | None = yaml.safe_load(m.group(1)) if m else None
        reason = "not a mapping" if m else "no frontmatter block"
    except yaml.YAMLError as exc:
        fm, reason = None, str(exc).splitlines()[0]
    if m is None or not isinstance(fm, dict):
        raise ValueError(f"agent '{stem}': frontmatter is not valid YAML ({reason})")
    model = fm.get("model")
    if model is not None and model not in MODEL_ALIASES:
        raise ValueError(f"agent '{stem}': unknown model alias '{model}'")
    return fm, m.group(2)


# ---------------------------------------------------------------- render
def _json_bytes(obj: object) -> bytes:
    return (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def render(repo: Path) -> tuple[bytes, dict[str, str]]:
    """Return (marketplace bytes, link map path→target)."""
    doc, ver = load(repo), version(repo)
    market = {
        "name": doc["name"],
        "owner": doc["owner"],
        "metadata": {"description": doc["description"], "version": ver},
        "plugins": [
            {
                "name": b["name"],
                "description": b["description"],
                "source": f"./{BUNDLES_DIR}/{b['name']}",
            }
            for b in doc["bundles"]
        ],
    }
    links: dict[str, str] = {}
    for b in doc["bundles"]:
        for s in b["skills"]:
            links[f"{BUNDLES_DIR}/{b['name']}/skills/{s}"] = f"../../../{SKILLS_DIR}/{s}"
        for a in b["agents"]:
            links[f"{BUNDLES_DIR}/{b['name']}/agents/{a}.md"] = f"../../../{AGENTS_DIR}/{a}.md"
        for m in b.get("mods", []):
            for sub, pattern in MOD_DATA if _is_modules_mod(repo, m) else ():
                for src in sorted((repo / SKILLS_DIR).glob(pattern)):
                    rel = Path(BUNDLES_DIR, b["name"], "data", sub, src.name)
                    if rel.as_posix() in links:
                        raise ValueError(
                            f"two skills ship {sub}/{src.name}: {src.relative_to(repo)} and "
                            f"{(rel.parent / links[rel.as_posix()]).as_posix()}; rename one"
                        )
                    links[rel.as_posix()] = os.path.relpath(src, repo / rel.parent)
    for a in sorted({a for b in doc["bundles"] for a in b["agents"]}):
        agent_frontmatter(
            repo, a
        )  # the bundle gate's alias check: an unknown alias fails make bundles
    return _json_bytes(market), links


def plugin_manifests(repo: Path) -> dict[str, bytes]:
    """bundles/<b>/.claude-plugin/plugin.json per bundle; it carries VERSION for /plugin."""
    doc, ver = load(repo), version(repo)
    names = {b["name"] for b in doc["bundles"]}
    out: dict[str, bytes] = {}
    for b in doc["bundles"]:
        manifest: _Manifest = {
            "name": b["name"],
            "version": ver,
            "description": b["description"],
            "author": PLUGIN_AUTHOR,
        }
        if (
            b["name"] != CORE_BUNDLE
        ):  # core first, then `requires` in order; unknown names are skipped
            wanted = ([CORE_BUNDLE] if CORE_BUNDLE in names else []) + [
                r for r in b.get("requires", []) if r in names and r != CORE_BUNDLE
            ]
            if wanted:
                manifest["dependencies"] = [f"{r}@{doc['name']}" for r in wanted]
        for m in b.get("mods", []):
            manifest.setdefault("hooks", []).append(f"./mods/{m}/{MOD_HOOKS}")
            if not _is_modules_mod(repo, m):  # types and userConfig are the modules mod's alone
                continue
            if (repo / MODS_DIR / m / MOD_TYPES).is_file():
                manifest["types"] = f"./mods/{m}/{MOD_TYPES}"
            if (repo / MODS_DIR / m / MOD_CONFIG).is_file() and (config := _mod_config(repo, m)):
                manifest["userConfig"] = config  # a mod with no settings declares none
        out[f"{BUNDLES_DIR}/{b['name']}/.claude-plugin/plugin.json"] = _json_bytes(manifest)
    return out


def _sync_package_version(repo: Path, ver: str) -> None:
    path = repo / PACKAGE_JSON
    if not path.exists():
        return
    data = json.loads(path.read_text(encoding="utf-8"))
    data["version"] = ver
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _sync_makefile_pin(repo: Path, ver: str) -> None:
    path = repo / PROJECT_MAKEFILE
    if path.exists():
        text = path.read_text(encoding="utf-8")
        path.write_text(_QUALITY_PIN.sub(lambda m: f"{m.group(1)}v{ver}", text), encoding="utf-8")


def model_copies(repo: Path) -> list[tuple[str, re.Pattern[str], str]]:
    """(file, pattern, model) of each copy of a model that the role inventory states and an existing
    file carries: the pins, and the `model:` line of each agent, which Claude Code reads nowhere else."""
    path = repo / ROLE_INVENTORY
    if not path.is_file():
        return []
    doc = json.loads(path.read_text(encoding="utf-8"))
    models, runs = doc.get("models", {}), doc.get("runs", {})
    out: list[tuple[str, re.Pattern[str], str]] = []
    for pin in MODEL_PINS:
        if not (repo / pin.path).is_file():
            continue
        alias = runs.get(pin.run)
        if alias not in models:
            raise ValueError(f"{ROLE_INVENTORY}: run '{pin.run}' has no model of `models`")
        out.append((pin.path, pin.line, models[alias] if pin.full_id else alias))
    for row in doc.get("roles", {}).values():
        for name in row.get("agents", []):
            rel = f"{AGENTS_DIR}/{name}.md"
            if row.get("model") is not None and (repo / rel).is_file():
                out.append((rel, AGENT_MODEL, row["model"]))
    return out


def _sync_models(repo: Path, copies: list[tuple[str, re.Pattern[str], str]]) -> None:
    for rel, line, model in copies:
        path = repo / rel
        text = path.read_text(encoding="utf-8")
        new = line.sub(rf"\g<1>{model}", text, count=1)
        if new != text:
            path.write_text(new, encoding="utf-8")


def _model_copy_errors(repo: Path) -> list[str]:
    out: list[str] = []
    for rel, line, model in model_copies(repo):
        found = line.search((repo / rel).read_text(encoding="utf-8"))
        if found is None or found.group(2) != model:
            has = f"'{found.group(2)}'" if found else "no model line"
            out.append(
                f"{rel} has {has}, {ROLE_INVENTORY} states '{model}' — change it there, run make bundles"
            )
    return out


def write(repo: Path) -> list[str]:
    """Write the marketplace, recreate bundles/ (links + plugin.json), refresh the schema copy
    and sync package.json and the copies of the role inventory's models (idempotent)."""
    market, links = render(repo)  # raises before anything is written
    _sync_models(repo, model_copies(repo))
    manifests = plugin_manifests(repo)
    shutil.rmtree(repo / BUNDLES_DIR, ignore_errors=True)
    for rel, data in ((MARKETPLACE, market), *manifests.items()):
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (repo / rel).write_bytes(data)
    for rel, target in links.items():
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (repo / rel).symlink_to(target)
    copies = _copies(repo)
    for rel, target in copies.items():
        dst = repo / rel
        if dst.is_symlink() or dst.is_file():
            dst.unlink()
        elif dst.exists():
            shutil.rmtree(dst)
        dst.parent.mkdir(parents=True, exist_ok=True)
        src = dst.parent / target
        if src.is_dir():
            shutil.copytree(src, dst, ignore=shutil.ignore_patterns(*_NOT_COPIED))
        else:
            shutil.copy2(src, dst)
    _sync_package_version(repo, version(repo))
    _sync_makefile_pin(repo, version(repo))
    setup = [setup_manifest.write(repo)] if (repo / setup_manifest.SCAFFOLD).exists() else []
    return [MARKETPLACE, *manifests, *links, *copies, *setup]


def _schema_copy(repo: Path) -> dict[str, str]:
    rel, target = SCHEMA_COPY
    return {rel: target} if (repo / rel).parent.joinpath(target).exists() else {}


def _mod_copies(repo: Path) -> dict[str, str]:
    """A mod is copied, not linked: the engine refuses a hooks module or types file behind a
    symlink (navigator DD-31)."""
    return {
        f"{BUNDLES_DIR}/{b['name']}/mods/{m}": f"../../../{MODS_DIR}/{m}"
        for b in load(repo)["bundles"]
        for m in b.get("mods", [])
    }


def _copies(repo: Path) -> dict[str, str]:
    return {**_schema_copy(repo), **_mod_copies(repo)}


def _tree(path: Path) -> dict[str, tuple[bytes, bool]]:
    """Every file under path (or path itself) with its bytes and executable bit."""
    files = (
        [path]
        if path.is_file()
        else sorted(
            p
            for p in path.rglob("*")
            if p.is_file()
            and not any(fnmatch(part, c) for part in p.relative_to(path).parts for c in _NOT_COPIED)
        )
    )
    return {p.relative_to(path).as_posix(): (p.read_bytes(), os.access(p, os.X_OK)) for p in files}


# ------------------------------------------------------------------ gate
def _copy_errors(repo: Path, copies: dict[str, str]) -> list[str]:
    out: list[str] = []
    for rel, target in copies.items():
        p = repo / rel
        if p.is_symlink():
            out.append(f"symlink, not a copy: {rel} — run make bundles")
        elif not p.exists():
            out.append(f"missing copy: {rel} — run make bundles")
        elif _tree(p) != _tree(p.parent / target):
            out.append(f"stale copy: {rel} — run make bundles, never edit it by hand")
    return out


def _wrong_links(repo: Path, links: dict[str, str]) -> list[str]:
    out: list[str] = []
    for rel, target in links.items():
        p = repo / rel
        if p.is_symlink():
            if os.readlink(p) != target:
                out.append(f"wrong link target: {rel} — run make bundles")
        elif p.exists():
            out.append(f"copy, not a symlink: {rel} — run make bundles")
        else:
            out.append(f"missing link: {rel} — run make bundles")
    return out


def _stale_files(repo: Path, files: dict[str, bytes]) -> list[str]:
    out: list[str] = []
    for rel, data in files.items():
        p = repo / rel
        if not p.is_file() or p.read_bytes() != data:
            out.append(f"{rel} {_STALE}")
    return out


def _orphans(
    repo: Path, links: dict[str, str], files: dict[str, bytes], copies: dict[str, str]
) -> list[str]:
    out: list[str] = []
    dirs = {Path(rel).parent.as_posix() for rel in [*links, *files, *copies]}
    dirs |= {Path(d).parent.as_posix() for d in dirs}
    root = repo / BUNDLES_DIR
    for dirpath, dirnames, filenames in os.walk(root):
        for name in list(dirnames) + filenames:
            rel = (Path(dirpath) / name).relative_to(repo).as_posix()
            if "/".join(Path(rel).parts[2:]) in _ENGINE_DEV:  # bundles/<b>/<path>
                if name in dirnames:
                    dirnames.remove(name)
            elif rel in links or rel in files or rel in copies:
                if name in dirnames:
                    dirnames.remove(name)  # never descend into an expected link location
            elif rel not in dirs:
                out.append(f"orphan: {rel}")
                if name in dirnames:
                    dirnames.remove(name)
    return out


def _link_errors(
    repo: Path, links: dict[str, str], files: dict[str, bytes], copies: dict[str, str]
) -> list[str]:
    """bundles/ holds exactly the expected links, generated files and copies, nothing else."""
    return [
        *_wrong_links(repo, links),
        *_stale_files(repo, files),
        *_orphans(repo, links, files, copies),
    ]


def _version_errors(repo: Path, ver: str) -> list[str]:
    out: list[str] = []
    readers: tuple[tuple[str, Callable[[_Versioned], str | None]], ...] = (
        (MARKETPLACE, lambda d: d.get("metadata", {}).get("version")),
        (PACKAGE_JSON, lambda d: d.get("version")),
    )
    for rel, read in readers:
        path = repo / rel
        if not path.exists():
            continue
        found = read(json.loads(path.read_text(encoding="utf-8")))
        if found != ver:
            out.append(
                f"version-sync: {rel} version '{found}' != VERSION '{ver}' — run make bundles"
            )
    mk = repo / PROJECT_MAKEFILE
    if mk.exists():
        pin = _QUALITY_PIN.search(mk.read_text(encoding="utf-8"))
        if not pin or pin.group(0)[len(pin.group(1)) :] != f"v{ver}":
            out.append(
                f"version-sync: {PROJECT_MAKEFILE} QUALITY_VERSION is not 'v{ver}' — run make bundles"
            )
    return out


def unreleased(repo: Path) -> list[str]:
    """Paths of skills, agents and mods listed in no bundle: work in progress, never published
    (rebundle-by-activity D-14). releases.yml drops them from the release tree."""
    doc = load(repo)
    skills = {s for b in doc["bundles"] for s in b["skills"]}
    agents = {a for b in doc["bundles"] for a in b["agents"]}
    out = [
        f"skills/{p.parent.name}"
        for p in (repo / "skills").glob("*/SKILL.md")
        if p.parent.name not in skills
    ]
    out += [f"agents/{p.name}" for p in (repo / "agents").glob("*.md") if p.stem not in agents]
    mods = {m for b in doc["bundles"] for m in b.get("mods", [])}
    out += [
        f"{MODS_DIR}/{p.name}"
        for p in (repo / MODS_DIR).glob("*")
        if p.is_dir() and p.name not in mods and p.name != _NODE_MODULES
    ]
    return sorted(out)


def gate_errors(repo: Path) -> list[str]:
    """Renderings match bundles.yaml + agents, bundles/ and the schema copy equal their sources,
    versions agree. [] == clean."""
    try:
        market, links = render(repo)
        out = _model_copy_errors(repo)
    except ValueError as exc:
        return [str(exc)]
    path = repo / MARKETPLACE
    if not path.exists() or path.read_bytes() != market:
        out.append(f"{MARKETPLACE} {_STALE}")
    copies = _copies(repo)
    out += _link_errors(repo, links, plugin_manifests(repo), copies)
    out += _copy_errors(repo, copies)
    out += _version_errors(repo, version(repo))
    return out

"""Catalogue checks: facets, use cases, dependencies, top-level folders, quality files, the document
register and the README inventory. Each function is `(repo: Path) -> list[str]`, [] when clean."""

from __future__ import annotations

import re
from pathlib import Path

import yaml

from tools import skill_inventory
from tools.repo_lint.reading import (
    _DOCS_SKIP_DIRS,
    _INSTALLED_FOLDERS,
    _PYCACHE,
    README,
    _bundle_list,
    _frontmatter,
    _own_plugins,
    _read,
    _skill_dirs,
    _skill_paths,
)
from tools.roadmap import derive as roadmap_derive
from tools.skill_inventory import USE_CASE_STATUSES, USE_CASES_DIR

FACETS_FILE = "facets.yaml"
_REGISTER_FILE = "docs/modules/ROOT/pages/development/index.adoc"
_REGISTER_SECTION = "== 8. Where things live"
# A row of the register table starts after a blank line; its first cell is `path` or `+folder/**+`.
_REGISTER_VIEW = re.compile(r"^\n\|\s*`\+?([^`]+?)\+?`", re.MULTILINE)


def facets_declared(repo: Path) -> list[str]:
    """Every skill and agent declares one allowed value per facet of facets.yaml under `metadata`
    (define-catalogue-model DEC-1, D-2). Silent where the repo has no facets.yaml."""
    path = repo / FACETS_FILE
    if not path.exists():
        return []
    vocab = (yaml.safe_load(path.read_text(encoding="utf-8")) or {}).get("facets", {})
    files = [(n, p) for n, p in _skill_paths(repo).items()]
    if (repo / "agents").exists():
        files += [(f"agents/{p.stem}", p) for p in sorted((repo / "agents").glob("*.md"))]
    out: list[str] = []
    for label, p in files:
        meta = (_frontmatter(p.read_text(encoding="utf-8")) or {}).get("metadata") or {}
        for facet, values in vocab.items():
            v = meta.get(facet) if isinstance(meta, dict) else None
            if v is None:
                out.append(f"{label}: missing facet 'metadata.{facet}'")
            elif not isinstance(v, str) or v not in values:
                out.append(f"{label}: facet '{facet}' is {v!r}; allowed: {', '.join(values)}")
    return out


# The bold-labelled blocks of spec.md (architecture-as-docs D-8).
USE_CASE_SECTIONS = (
    "Brief Description",
    "Stakeholders and Interests",
    "Out of Scope",
    "Artefacts",
    "Evidence",
    "Feedback Loop",
    "Slices",
    "Open Points",
)
# Each fact has one home: spec.md (by the pattern the generator reads it with) or catalogue.yaml (D-6).
_UC_SPEC_FIELDS = skill_inventory._UC_BODY
_SERVED_BY = "served_by"
_UC_CATALOGUE_FIELDS = ("area", _SERVED_BY, "status")
_UC_THEN, _UC_AND = "\n- **THEN** ", "\n- **AND** "  # an extension's outcome and its guarantee
# The sections the form carries as parts of its scenarios.
_UC_SCENARIO_PARTS = {
    "Preconditions (GIVEN)": r"^- \*\*GIVEN\*\* ",
    "Main Success Scenario (.MS)": r"^#### Scenario: \S+\.MS ",
    "Extensions (.E)": r"^#### Scenario: \S+\.E\d",
}


def _use_case_folders(repo: Path) -> list[Path]:
    root = repo / USE_CASES_DIR
    return sorted(d for d in root.iterdir() if d.is_dir()) if root.exists() else []


def _use_case_facts(folder: Path) -> dict[str, object] | None:
    """catalogue.yaml as a mapping; None where it is absent or not one."""
    path = folder / "catalogue.yaml"
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) if path.exists() else None
    except yaml.YAMLError:
        return None
    return data if isinstance(data, dict) else None


def _use_case_body(rel: str, text: str) -> list[str]:
    """spec.md's share of the rule: its fields and every section of the form."""
    out = [
        f"{rel}: missing '{k}'"
        for k, pattern in _UC_SPEC_FIELDS.items()
        if not pattern.search(text)
    ]
    out += [
        f"{rel}: no '**{h}:**' block"
        for h in USE_CASE_SECTIONS
        if not re.search(rf"^\*\*{re.escape(h)}:\*\*", text, re.MULTILINE)
    ]
    out += [
        f"{rel}: no {part}"
        for part, pattern in _UC_SCENARIO_PARTS.items()
        if not re.search(pattern, text, re.MULTILINE)
    ]
    extensions = [
        b
        for b in re.split(r"^#### Scenario: ", text, flags=re.MULTILINE)
        if re.match(r"\S+\.E\d", b)
    ]
    return out + [
        f"{rel}: no Minimal Guarantees (AND under an extension's THEN) in {b.split()[0]}"
        for b in extensions
        if _UC_AND not in b.partition(_UC_THEN)[2]
    ]


def _use_case_title_errors(repo: Path, folder: Path, text: str, seen: dict[str, str]) -> list[str]:
    """spec.md's title line: the id, once in the catalogue, and the folder named after the title."""
    rel = f"{USE_CASES_DIR}/{folder.name}/spec.md"
    title = skill_inventory._UC_TITLE.match(text)
    if not title:
        return [f"{rel}: missing 'id'", f"{rel}: missing 'title'"]
    out: list[str] = []
    uid, name = title["id"], title["title"].strip()
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    if folder.name not in (slug, f"{slug}-use-case"):  # D-7
        out.append(f"{rel}: folder does not match the title '{name}'")
    elif folder.name != slug and not (repo / "openspec/specs" / slug).is_dir():
        out.append(f"{rel}: suffix '-use-case' without a capability 'openspec/specs/{slug}'")
    if uid in seen:
        out.append(f"{rel}: duplicate id '{uid}' (also {seen[uid]})")
    seen.setdefault(uid, rel)
    return out


def _use_case_fact_errors(rel: str, fm: dict[str, object], areas: dict[str, object]) -> list[str]:
    """catalogue.yaml's keys: none of spec.md's, each of its own, a known area and status."""
    out = [
        f"{rel}: '{k}' belongs in spec.md only"
        for k in ("id", "title", *_UC_SPEC_FIELDS)
        if k in fm
    ]
    out += [
        f"{rel}: missing '{k}'"
        for k in _UC_CATALOGUE_FIELDS
        if (k not in fm if k == _SERVED_BY else not fm.get(k))
    ]
    if fm.get("area") and fm["area"] not in areas:
        out.append(f"{rel}: area '{fm['area']}' is not in {FACETS_FILE}")
    if fm.get("status") and fm["status"] not in USE_CASE_STATUSES:
        out.append(f"{rel}: status '{fm['status']}'; allowed: {', '.join(USE_CASE_STATUSES)}")
    return out


def _served_by_errors(
    rel: str, fm: dict[str, object], agents: set[str], skills: set[str]
) -> list[str]:
    out: list[str] = []
    served = fm.get(_SERVED_BY) or {}
    if not isinstance(served, dict):
        out.append(f"{rel}: served_by must be {{agents: [...], skills: [...]}}")
        served = {}
    out += [
        f"{rel}: served_by agent '{a}' is not in agents/"
        for a in served.get("agents") or []
        if a not in agents
    ]
    out += [
        f"{rel}: served_by skill '{s}' is not in skills/"
        for s in served.get("skills") or []
        if s not in skills
    ]
    return out


def use_case_catalogue(repo: Path) -> list[str]:
    """Every `architecture/use-cases/<name>/` holds a White use case: spec.md in the use case form and
    catalogue.yaml with its catalogue facts (architecture-as-docs D-6 to D-8). Silent where the repo
    has no architecture/use-cases/."""
    vocab = (
        (yaml.safe_load((repo / FACETS_FILE).read_text(encoding="utf-8")) or {}).get("facets", {})
        if (repo / FACETS_FILE).exists()
        else {}
    )
    areas = vocab.get("area", {})
    skills = set(_skill_paths(repo))
    agents = (
        {p.stem for p in (repo / "agents").glob("*.md")} if (repo / "agents").exists() else set()
    )
    seen: dict[str, str] = {}
    out: list[str] = []
    for folder in _use_case_folders(repo):
        home = f"{USE_CASES_DIR}/{folder.name}"
        absent = [
            f"{home}: no {n}" for n in ("spec.md", "catalogue.yaml") if not (folder / n).exists()
        ]
        if absent:
            out += absent
            continue
        rel = f"{home}/spec.md"
        text = (folder / "spec.md").read_text(encoding="utf-8")
        out += _use_case_title_errors(repo, folder, text, seen)
        out += _use_case_body(rel, text)

        rel = f"{home}/catalogue.yaml"
        fm = _use_case_facts(folder)
        if fm is None:
            out.append(f"{rel}: not a YAML mapping")
            continue
        out += _use_case_fact_errors(rel, fm, areas)
        out += _served_by_errors(rel, fm, agents, skills)
    return out


def use_case_coverage(repo: Path) -> list[str]:
    """Every skill and agent appears in the served_by of at least one use case (rebundle-by-activity
    D-2). Silent where the repo has no architecture/use-cases/."""
    if not (repo / USE_CASES_DIR).exists():
        return []
    served: set[str] = set()
    for folder in _use_case_folders(repo):
        by = (_use_case_facts(folder) or {}).get("served_by") or {}
        if isinstance(by, dict):
            served |= {f"agents/{a}" for a in by.get("agents") or []}
            served |= {f"skills/{s}" for s in by.get("skills") or []}
    agents = (
        sorted(p.stem for p in (repo / "agents").glob("*.md")) if (repo / "agents").exists() else []
    )
    return [
        f"{item}: serves no use case (add it to a use case's served_by)"
        for item in [f"skills/{s}" for s in sorted(_skill_paths(repo))]
        + [f"agents/{a}" for a in agents]
        if item not in served
    ]


_DEP_REQUIRED = ("name", "kind", "source", "pin", "provenance", "used_by", "claude_install")
_DEP_OPTIONAL = (
    "summary",
    "transport",
    "notes",
    "why",
    "hosting",
    "skills",
    "bundle",
    "optional",
    "per_project",
)
_KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
_SKILLS_CLI = "skills-cli"  # the entry whose pin the install commands repeat
_MCP_SERVER_KIND, _SKILL_KIND = "mcp-server", "skill"
_DEP_BUNDLE, _DEP_SKILLS = "bundle", "skills"  # the optional keys of an entry


def dependencies_register(repo: Path) -> list[str]:
    """dependencies.yaml entries carry the D-7 fields (rebundle-by-activity): known keys, a known
    kind and the required fields."""
    path = repo / skill_inventory.DEPENDENCIES_FILE
    if not path.exists():
        return []
    entries = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    if not isinstance(entries, list):
        return [f"{path.name}: must be a list of entries"]
    out: list[str] = []
    owners: dict[str, str] = {}
    listed = _bundle_list(
        repo
    )  # None: invalid file, `bundle_gates` reports it and membership skips
    bundle_names = None if listed is None else {b["name"] for b in listed} | set(_own_plugins(repo))
    cli_pin = next(
        (
            str(d.get("pin"))
            for d in entries
            if isinstance(d, dict) and d.get("name") == _SKILLS_CLI
        ),
        None,
    )
    for d in entries:
        if not isinstance(d, dict):
            out.append(f"{path.name}: entry {d!r} is not a mapping")
            continue
        who = f"{path.name}: '{d.get('name', '?')}'"
        out += [f"{who} unknown key '{k}'" for k in d if k not in _DEP_REQUIRED + _DEP_OPTIONAL]
        out += [f"{who} missing '{k}'" for k in _DEP_REQUIRED if not d.get(k)]
        out += [
            f"{who} '{k}' must be true or false"
            for k in ("optional", "per_project")
            if not isinstance(d.get(k, False), bool)
        ]
        if d.get("kind") and d["kind"] not in skill_inventory.DEPENDENCY_KINDS:
            out.append(
                f"{who} kind '{d['kind']}'; allowed: {', '.join(skill_inventory.DEPENDENCY_KINDS)}"
            )
        if d.get("kind") == _MCP_SERVER_KIND and not d.get("transport"):
            out.append(f"{who} missing 'transport' (required for an mcp-server)")
        out += _dep_skills(repo, d, who, owners)
        out += _dep_bundle(d, who, bundle_names, cli_pin)
    # The navigator's TC-16 reads `skills:` with a line reader: only the inline `[a, b]` form, bare
    # names, at entry level (DD-28, DD-38); text inside a block string is deeper and never matches.
    out += [
        f"{path.name}: line {i}: 'skills:' must be an inline list of bare names, `skills: [a, b]`"
        for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
        if re.match(r"^(- |  )skills:", line)
        and not re.match(r"^(- |  )skills:\s*\[[^\]'\"]*\]\s*(#.*)?$", line)
    ]
    return out


_COMMIT = re.compile(r"[0-9a-f]{40}(?![0-9a-f])")


def _dep_bundle(
    d: dict[str, object], who: str, bundle_names: set[str] | None, cli_pin: str | None
) -> list[str]:
    """The optional `bundle:` key (orchestrate-external-skills D-8, D-17, D-18): a bundle of
    bundles.yaml or a plugin of ours in the register (skipped when bundles.yaml is invalid), on a
    `skill` entry that lists its skills, whose pin, install commands and skill list agree."""
    if _DEP_BUNDLE not in d:
        return []
    out: list[str] = []
    if not isinstance(d["bundle"], str):
        out.append(f"{who} 'bundle' must be a bundle name")
    elif bundle_names is not None and d["bundle"] not in bundle_names:
        out.append(f"{who} bundle '{d['bundle']}' is not a bundle of bundles.yaml")
    if d.get("kind") != _SKILL_KIND:
        out.append(f"{who} 'bundle' needs kind 'skill'")
    skills = d.get("skills")
    if not (isinstance(skills, list) and skills):
        out.append(f"{who} 'bundle' needs a non-empty 'skills' list")
        skills = None
    return out + _dep_commands(d, who, skills, cli_pin)


def _dep_commands(
    d: dict[str, object], who: str, skills: list[object] | None, cli_pin: str | None
) -> list[str]:
    """D-18: the pin starts with a 40-character commit, and each install command carries it,
    names exactly `skills` after `--skill`, and runs the `skills-cli` pin."""
    commit = _COMMIT.match(str(d.get("pin") or ""))
    out = [] if commit else [f"{who} 'pin' must start with a 40-character commit"]
    field = "claude_install"
    cmd = str(d.get(field) or "")
    if commit and f"#{commit.group(0)}" not in cmd:
        out.append(f"{who} '{field}' must carry '#{commit.group(0)}'")
    named = re.search(r"--skill (.*?) --", cmd)
    if skills and named and named.group(1).split() != skills:
        out.append(
            f"{who} '{field}' names skills '{named.group(1)}', not '{' '.join(map(str, skills))}'"
        )
    version = re.search(r"skills@(\S+)", cmd)
    if cli_pin and version and version.group(1) != cli_pin:
        out.append(
            f"{who} '{field}' uses skills@{version.group(1)}, not the skills-cli pin {cli_pin}"
        )
    return out


def _dep_skills(repo: Path, d: dict[str, object], who: str, owners: dict[str, str]) -> list[str]:
    """The optional `skills:` list (navigator DD-28): kebab names, each in one entry, none shadowing
    a `skills/` directory."""
    if _DEP_SKILLS not in d:
        return []
    names = d["skills"]
    if not isinstance(names, list):
        return [f"{who} 'skills' must be a list"]
    out: list[str] = []
    for n in names:
        if not isinstance(n, str) or not _KEBAB.match(n):
            out.append(f"{who} skill name {n!r} is not kebab-case")
        elif n in owners:
            out.append(f"{who} skill '{n}' is already listed by '{owners[n]}'")
        elif (repo / "skills" / n).is_dir():
            out.append(f"{who} skill '{n}' is a skills/ directory of this catalogue")
        else:
            owners[n] = str(d.get("name", "?"))
    return out


ROADMAP = roadmap_derive.ROADMAP_FILE


def _roadmap_ids(path: Path) -> set[str]:
    """The ids of the roadmap's EPICs and issues; `make roadmap` owns the file's shape."""
    doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    entries = [e for i in doc.get("initiatives") or [] for e in i.get("epics") or []]
    return {e.get("id") for e in entries + (doc.get("issues") or [])}


def use_case_changes_registered(repo: Path) -> list[str]:
    """A partial or missing use case names a change that the roadmap lists
    (architecture-as-docs DEC-4). Silent without architecture/use-cases/ or without the roadmap."""
    roadmap = repo / ROADMAP
    if not roadmap.exists():
        return []
    listed = _roadmap_ids(roadmap)
    out: list[str] = []
    for folder in _use_case_folders(repo):
        fm = _use_case_facts(folder) or {}
        status, change = fm.get("status"), str(fm.get("change") or "")
        if status not in ("partial", "missing"):
            continue
        rel = f"{USE_CASES_DIR}/{folder.name}/catalogue.yaml"
        if not change:
            out.append(f"{rel}: status '{status}' needs a change listed in {ROADMAP}")
        elif change not in listed:
            out.append(f"{rel}: change '{change}' is not in {ROADMAP}")
    return out


TOP_LEVEL_FOLDERS = (
    "skills",
    "agents",
    "mods",
    "openspec",
    "docs",
    "tools",
    "tests",
    "quality",
    "architecture",
    ".github",
    ".claude-plugin",
)
_GENERATED_FOLDERS = (
    "bundles",
    "build",
)  # make bundles (committed symlinks), make records-rdf (ignored)


def top_level_folders(repo: Path) -> list[str]:
    """Only the allowed folders sit at the top level (rebundle-by-activity D-13); other hidden
    folders (.git, .venv, a CLI's own) and generated ones are not the repo's structure."""
    return [
        f"{d.name}/: not an allowed top-level folder (allowed: {', '.join(TOP_LEVEL_FOLDERS)})"
        for d in sorted(repo.iterdir())
        if d.is_dir()
        and not d.name.startswith(".")
        and d.name not in TOP_LEVEL_FOLDERS
        and d.name not in _GENERATED_FOLDERS
        and d.name not in _INSTALLED_FOLDERS
    ]


_QUALITY_DIR = "quality"
_YML_SUFFIX, _FIXTURE_SUFFIX = ".yml", ".py"
_QUALITY_RULE_SUFFIXES = (".yaml", _YML_SUFFIX, ".json", ".ini")


def quality_files(repo: Path) -> list[str]:
    """A Quality check is an executable rule or configuration and carries no prose
    (harden-checks-and-tests D-1): under quality/ only the root README.md, rule and configuration
    files, and a `.py` Semgrep fixture beside a rule `.yaml` of the same stem. Semgrep rules are
    `.yaml` only (the fixture check reads that suffix). The README names every rule and
    configuration file by its exact path under quality/ in backticks."""
    root = repo / _QUALITY_DIR
    if not root.is_dir():
        return []
    readme, out = root / "README.md", []
    try:
        readme_text = readme.read_text(encoding="utf-8") if readme.exists() else ""
    except (OSError, UnicodeDecodeError) as error:
        out.append(f"{_QUALITY_DIR}/README.md: cannot be read ({type(error).__name__})")
        readme_text = None  # one finding for the README; the named check cannot run
    for p in sorted(f for f in root.rglob("*") if f.is_file() and _PYCACHE not in f.parts):
        out += _quality_file_errors(p, p.relative_to(root).as_posix(), readme_text)
    return out


def _quality_file_errors(p: Path, rel: str, readme_text: str | None) -> list[str]:
    """The one message of a file under quality/ that is no check; `rel` is its path under quality/."""
    shown, out = f"{_QUALITY_DIR}/{rel}", []
    if p.name == README:
        if rel != README:
            out.append(f"{shown}: a nested README.md is prose; only quality/README.md is allowed")
    elif p.suffix == _FIXTURE_SUFFIX:
        if not p.with_suffix(".yaml").exists():
            out.append(
                f"{shown}: a .py is allowed only as the fixture of a rule .yaml of the same name"
            )
    elif p.suffix not in _QUALITY_RULE_SUFFIXES:
        out.append(
            f"{shown}: not a check; allowed are {', '.join(_QUALITY_RULE_SUFFIXES)}, "
            "a Semgrep fixture .py and the root README.md"
        )
    elif p.suffix == _YML_SUFFIX and rel.startswith("semgrep/"):
        out.append(f"{shown}: a Semgrep rule is a .yaml file")
    elif readme_text is not None and f"`{rel}`" not in readme_text:
        out.append(f"{shown}: not named in quality/README.md (write `{rel}` in backticks)")
    return out


def _register_views(repo: Path) -> list[str] | None:
    path = repo / _REGISTER_FILE
    if not path.exists():
        return None
    text = path.read_text(encoding="utf-8")
    start = text.find(_REGISTER_SECTION)
    if start < 0:
        return []
    end = text.find("\n== ", start + 1)
    return _REGISTER_VIEW.findall(text[start : end if end > 0 else len(text)])


def doc_register_complete(repo: Path) -> list[str]:
    """Every documentation file matches a row of the register in the method's section 8: an exact
    path, or a `folder/**` prefix covering every file below it (define-catalogue-model D-8, D-10)."""
    views = _register_views(repo)
    if views is None:
        return []
    exact = {v for v in views if not v.endswith("/**")}
    prefixes = tuple(v[:-2] for v in views if v.endswith("/**"))
    found = (
        p.relative_to(repo)
        for p in (repo / "docs").rglob("*")  # nothing without docs/
        if p.suffix in (".md", ".adoc")
    )
    docs = sorted(p.as_posix() for p in found if not _DOCS_SKIP_DIRS & set(p.parts))
    docs += [f for f in ("README.md", "AGENTS.md", "CLAUDE.md") if (repo / f).exists()]
    return [
        f"{f}: not in the documentation register ({_REGISTER_FILE} §8)"
        for f in docs
        if f not in exact and not f.startswith(prefixes)
    ]


def readme_inventory_gaps(repo: Path) -> list[str]:
    readme = _read(repo, README)
    out: list[str] = []
    for name in _skill_dirs(repo):
        if not re.search(rf"(^|[^\w-]){re.escape(name)}([^\w-]|$)", readme):
            out.append(f"README does not list skill '{name}'")
    return out

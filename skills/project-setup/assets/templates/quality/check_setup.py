#!/usr/bin/env python3
"""Report how far a scaffolded repository has drifted from the current scaffold. Standard library only.

    python3 scripts/quality/check_setup.py MANIFEST [root] [--fan] [--rubric]

MANIFEST is skillery's quality/setup-manifest.json (`make check-setup` downloads it). Under `root`
(default: the current folder) it reports, as `file:line: topic: reason`, sorted: files the scaffold
lays down and the repository lacks, pins (QUALITY_VERSION, OPENSPEC_VERSION, the AGENTS.md template
version) behind the manifest, scripts under scripts/quality/ whose bytes differ from the
manifest's, and a CODE_OF_CONDUCT.md whose address for reports was never set. A pin ahead is not a
finding. The archetype and the tier, which choose the manifest's list of files, come from the
settings (through skillery_conf.py, beside this file). Where check_profile.py and
scripts/quality/assurance-tiers.tsv exist, the lines of that check are repeated once. Silent when current. `--fan` adds one `fan: <pkg>/<sub>: in <n>, out <n>` line per
direct subpackage (how many other components import it, and it imports); it never changes the exit
code. `--rubric` prints the gap rubric of scripts/quality/setup-rubric.tsv: `rubric: <id>: ...` per
row (exit 2 when it cannot be read). Exit codes: 0 current, 1 a finding, 2 cannot read, an unknown
flag or a crash of the profile check (the larger of its own and the profile check's).
"""

import ast
import hashlib
import json
import re
import subprocess
import sys
from itertools import zip_longest
from pathlib import Path

sys.dont_write_bytecode = True  # a report leaves no __pycache__ in the repository
sys.path.insert(0, str(Path(__file__).parent))
try:
    import skillery_conf
except ImportError:
    print("needs skillery_conf.py beside it", file=sys.stderr)
    sys.exit(2)

USAGE = "usage: check_setup.py MANIFEST [root] [--fan] [--rubric]"
FAN = "--fan"
RUBRIC = "--rubric"
FLAGS = (FAN, RUBRIC)
VERSION_KEYS = ("version", "quality_version", "template_version", "openspec_version")
MANIFEST_KEYS = (*VERSION_KEYS, "files", "scripts")
DOC_ONLY = "doc-only"
REGISTRY = "scripts/quality/assurance-tiers.tsv"  # there exactly where a tier applies
NO_CONTACT = "CONDUCT-CONTACT-NOT-SET"  # what scaffold.sh writes without --conduct-contact
PARENT = ".."
RUBRIC_FIELDS = 3
PERSON = "person"


class UnreadableError(Exception):
    """An input cannot be read; the message is one line naming the file."""


Unreadable = UnreadableError


def read_manifest(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError, RecursionError) as error:
        raise Unreadable(f"{path}:1: manifest: cannot read ({type(error).__name__})") from error
    if not isinstance(data, dict) or any(key not in data for key in MANIFEST_KEYS):
        raise Unreadable(f"{path}:1: manifest: lacks one of {', '.join(MANIFEST_KEYS)}")
    for key in VERSION_KEYS:
        if not isinstance(data[key], str) or parse_version(data[key]) is None:
            raise Unreadable(f"{path}:1: manifest: {key} is not a version string")
    files, scripts = data["files"], data["scripts"]
    if not isinstance(files, dict) or not all(
        isinstance(paths, list) and all(isinstance(p, str) for p in paths)
        for paths in files.values()
    ):
        raise Unreadable(f"{path}:1: manifest: files must map each key to a list of paths")
    if not isinstance(scripts, dict) or not all(isinstance(h, str) for h in scripts.values()):
        raise Unreadable(f"{path}:1: manifest: scripts must map each path to a hash string")
    return data


def inside(root, relative):
    """The path under root, or Unreadable when it is absolute, has a `..` part or resolves outside root."""
    parts = Path(relative).parts
    target = Path(root) / relative
    try:
        escapes = (
            Path(relative).is_absolute()
            or PARENT in parts
            or not target.resolve().is_relative_to(Path(root).resolve())
        )
    except (OSError, RuntimeError, ValueError):
        escapes = True
    if escapes:
        raise Unreadable(f"{relative}:1: manifest: path is outside the repository")
    return target


def read_text(path):
    try:
        return Path(path).read_text(encoding="utf-8")
    except (OSError, ValueError):
        return None


def parse_version(text):
    """Integer tuple of `v1.2.3` or `1.2.3`; None when it does not parse."""
    parts = text.removeprefix("v").split(".")
    return (
        tuple(int(p) for p in parts)
        if all(re.fullmatch(r"[0-9]{1,9}", p, re.ASCII) for p in parts)
        else None
    )


def pin_line(lines, pattern):
    """(line number, value) of the first match, else (1, None)."""
    for number, line in enumerate(lines, start=1):
        if found := re.match(pattern, line):
            return number, found.group(1)
    return 1, None


def behind(label, path, line, have, want):
    """One finding line when `have` is behind `want`, unparseable or missing; none when ahead or equal."""
    if have is None:
        return [f"{path}:{line}: versions: {label} missing"]
    have_v, want_v = parse_version(have), parse_version(want)
    if have_v is None or want_v is None:
        return [f"{path}:{line}: versions: {label} {have} is not a version"]
    pairs = list(zip_longest(have_v, want_v, fillvalue=0))  # 1.4 is 1.4.0
    late = [mine for mine, _ in pairs] < [theirs for _, theirs in pairs]
    return [f"{path}:{line}: versions: {label} {have} is behind {want}"] if late else []


def expected_files(manifest, key, source):
    """The files of the key, which `source` gave; without a key, those of every code key."""
    files = manifest["files"]
    if key is not None:
        if key not in files:
            raise Unreadable(f"{source}:1: manifest: has no key {key}")
        if not files[key]:
            raise Unreadable(f"{source}:1: manifest: key {key} lists no files")
        return set(files[key])
    code = [set(paths) for name, paths in files.items() if name != DOC_ONLY]
    return set.intersection(*code) if code else set()


def profile_key(root):
    """(manifest key, the file that gives it): doc-only when the Makefile says so, None without the
    registry, else `<archetype>/<tier>` of the settings, as written or the default."""
    makefile = read_text(root / "Makefile") or ""
    _, archetype = pin_line(makefile.splitlines(), r"ARCHETYPE\s*[:?]?=\s*(\S+)")
    if archetype == DOC_ONLY:
        return DOC_ONLY, "Makefile"
    if not (root / REGISTRY).is_file():
        return None, REGISTRY
    answer = skillery_conf.read(root)
    tier = skillery_conf.tier_of(answer, skillery_conf.read_optional(root / skillery_conf.STYLES))
    archetype = answer.archetype
    if archetype is None:  # an empty or unknown name is no product: the manifest has no such key
        archetype = skillery_conf.KEYS["archetype"]
    return f"{archetype}/{tier}", answer.profile_file


def unset_contact(root):
    """One finding per line of CODE_OF_CONDUCT.md that still holds the scaffold's marker."""
    text = read_text(root / "CODE_OF_CONDUCT.md") or ""
    return [
        f"CODE_OF_CONDUCT.md:{number}: conduct: no address for reports: replace {NO_CONTACT}"
        for number, line in enumerate(text.splitlines(), start=1)
        if NO_CONTACT in line
    ]


def _pin_findings(manifest, root):
    """The pins of the Makefile and of AGENTS.md that are behind the manifest."""
    found = []
    makefile = read_text(root / "Makefile")
    if makefile is not None:
        for name, key in (
            ("QUALITY_VERSION", "quality_version"),
            ("OPENSPEC_VERSION", "openspec_version"),
        ):
            line, have = pin_line(makefile.splitlines(), rf"{name}\s*[:?]?=\s*(\S*)")
            found += behind(name, "Makefile", line, have or None, manifest[key])
    agents = read_text(root / "AGENTS.md")
    if agents is not None:
        line, have = pin_line(
            agents.splitlines(), r".*?<!--\s*meaningfy-template-version:\s*(\S+?)\s*-->"
        )
        found += behind("template", "AGENTS.md", line, have, manifest["template_version"])
    return found


def _script_findings(manifest, root):
    """The scripts of the manifest whose bytes differ from it or cannot be read."""
    found = []
    for path, digest in sorted(manifest["scripts"].items()):
        target = root / path
        if not target.is_file():
            continue
        try:
            same = hashlib.sha256(target.read_bytes()).hexdigest() == digest
        except OSError:
            found.append(f"{path}:1: versions: cannot read")
            continue
        if not same:
            found.append(f"{path}:1: versions: differs from {manifest['version']}")
    return found


def problems(manifest, root):
    root = Path(root)
    found = []
    for path in (*(p for paths in manifest["files"].values() for p in paths), *manifest["scripts"]):
        inside(root, path)
    key, source = profile_key(root)
    expected = expected_files(manifest, key, source)
    if key is None:
        found.append(f"{REGISTRY}:1: files: missing")
        expected.discard(REGISTRY)  # one line, also when every key lists it
    for path in sorted(expected):
        if not (root / path).exists() and not (root / path).is_symlink():
            found.append(f"{path}:1: files: missing")
    found += _pin_findings(manifest, root)
    found += unset_contact(root)
    found += _script_findings(manifest, root)
    return sorted(found)


def profile_lines(root):
    """(lines, exit code) of check_profile.py when it and the registry exist; else ([], 0)."""
    script = root / "scripts/quality/check_profile.py"
    if not script.is_file() or not (root / REGISTRY).is_file():
        return [], 0
    done = subprocess.run([sys.executable, str(script), str(root)], capture_output=True, text=True)
    if done.stderr:
        print(done.stderr, end="", file=sys.stderr)
    # Python exits 1 on a crash too; a real finding always prints its line
    if done.returncode not in (0, 1, 2) or (done.returncode == 1 and not done.stdout):
        print(
            "scripts/quality/check_profile.py:1: profile: did not run to its end", file=sys.stderr
        )
        return [], 2
    return done.stdout.splitlines(), done.returncode


def imported_components(path, package, parts, known):
    """Components of `package` the file imports. `parts` is the file's own package path."""
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, SyntaxError):
        return set()
    found = set()

    def add(module, names=()):
        if not module or module[0] != package:
            return
        if len(module) > 1:
            found.add(module[1])
        else:
            found.update(names)

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                add(alias.name.split("."))
        elif isinstance(node, ast.ImportFrom):
            base = parts[: len(parts) - (node.level - 1)] if node.level else []
            add(
                base + (node.module.split(".") if node.module else []), [a.name for a in node.names]
            )
    return found & known


def fan_lines(root):
    """`fan: <pkg>/<sub>: in <n>, out <n>` per direct subpackage (components imported / importing)."""
    makefile = read_text(root / "Makefile") or ""
    _, package = pin_line(makefile.splitlines(), r"PACKAGE_NAME\s*[:?]?=\s*(\S+)")
    if package is None:
        return ["fan: PACKAGE_NAME not found in the Makefile"]
    base = inside(root, package)
    try:
        subs = (
            sorted(p.name for p in base.glob("*") if (p / "__init__.py").is_file())
            if base.is_dir()
            else []
        )
        if not subs:
            return ["fan: no subpackages"]
        out = {sub: set() for sub in subs}
        for sub in subs:
            for path in (base / sub).rglob("*.py"):
                parts = [package, *path.relative_to(base).parent.parts]
                out[sub] |= imported_components(path, package, parts, set(subs)) - {sub}
    except OSError as error:
        raise Unreadable(f"{package}:1: fan: cannot read ({type(error).__name__})") from error
    return [
        f"fan: {package}/{sub}: in {sum(sub in targets for targets in out.values())}, out {len(out[sub])}"
        for sub in subs
    ]


def rubric_rows(root):
    path = root / "scripts/quality/setup-rubric.tsv"
    text = read_text(path)
    if text is None:
        raise Unreadable(f"{path}:1: rubric: cannot read")
    rows = []
    for number, line in enumerate(text.splitlines(), start=1):
        if line.strip() and not line.startswith("#"):
            fields = line.split("\t")
            if len(fields) != RUBRIC_FIELDS:
                raise Unreadable(f"{path}:{number}: rubric: expected 3 fields, got {len(fields)}")
            rows.append(fields)
    return rows


def effective_levels(root):
    """{registry id: level} from the settings and the registry, or {} when the registry or the
    profile check is absent."""
    if not (root / REGISTRY).is_file() or not (root / "scripts/quality/check_profile.py").is_file():
        return {}
    answer = skillery_conf.read(root)
    tier = skillery_conf.tier_of(answer, skillery_conf.read_optional(root / skillery_conf.STYLES))
    sys.path.insert(0, str(root / "scripts/quality"))
    try:
        try:
            import check_profile
        except (Exception, SystemExit) as error:  # a broken copy, or no module beside it
            raise Unreadable(
                f"{root}/scripts/quality/check_profile.py:1: rubric: cannot load "
                f"({type(error).__name__})"
            ) from error
        rows = check_profile.registry(root / REGISTRY)
        column = check_profile.TIER_COLUMN[tier]
        levels = {id_: row[column] for id_, row in rows.items()}
        levels.update({o["check"]: o["level"] for o in answer.override if o.get("check") in rows})
        return levels
    except Unreadable:
        raise
    except (KeyError, check_profile.Unreadable) as error:
        raise Unreadable(
            f"{root}/{answer.profile_file}:1: rubric: cannot rate ({error})"
        ) from error
    finally:
        sys.path.pop(0)


def rubric_lines(root, profile_output):
    """`rubric: <id>: ...` per row: by hand for a person row, the level and finding count for a profile row."""
    levels = effective_levels(root)
    lines = []
    for id_, source, conformant in rubric_rows(root):
        registry_id = source.removeprefix("profile:")
        if source == PERSON or registry_id not in levels:
            lines.append(f"rubric: {id_}: rate by hand: {conformant}")
        else:
            count = sum(f": {registry_id}: " in line for line in profile_output)
            lines.append(f"rubric: {id_}: {levels[registry_id]}, {count} findings")
    return lines


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    flags = [a for a in args if a.startswith("--")]
    args = [a for a in args if not a.startswith("--")]
    unknown = [flag for flag in flags if flag not in FLAGS]
    if unknown or not args:
        print(f"unknown flag {unknown[0]}; {USAGE}" if unknown else USAGE, file=sys.stderr)
        return 2
    root = Path(args[1] if len(args) > 1 else ".")
    try:
        found = problems(read_manifest(args[0]), root)
    except (Unreadable, skillery_conf.UnreadableError) as error:
        print(" ".join(str(error).split()), file=sys.stderr)
        return 2
    lines, profile_exit = profile_lines(root)
    found = sorted(found + lines)
    if found:
        print("\n".join(found))
    try:
        if FAN in flags:
            print("\n".join(fan_lines(root)))
        if RUBRIC in flags:
            print("\n".join(rubric_lines(root, lines)))
    except (Unreadable, skillery_conf.UnreadableError) as error:
        print(" ".join(str(error).split()), file=sys.stderr)
        return 2
    return max(1 if found else 0, profile_exit)


if __name__ == "__main__":
    sys.exit(main())

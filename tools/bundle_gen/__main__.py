"""Entrypoint: `python -m tools.bundle_gen [generate|check|unreleased] [repo]`.

`generate` (default) writes the renderings and syncs `package.json` version.
`check` runs the read-only gate (`make lint` runs the same gate via repo_lint).
`unreleased` prints the work-in-progress paths (listed in no bundle), one per line.
"""

import sys
from pathlib import Path

from tools.bundle_gen.gen import gate_errors, unreleased, write

_CHECK = "check"
_UNRELEASED = "unreleased"


def main(argv: list[str] | None = None) -> int:
    args = list(argv or [])
    cmd = args[0] if args and args[0] in ("generate", _CHECK, _UNRELEASED) else "generate"
    rest = [a for a in args if a not in ("generate", _CHECK, _UNRELEASED)]
    repo = Path(rest[0]) if rest else Path(__file__).resolve().parents[2]

    if cmd == _UNRELEASED:
        print("\n".join(unreleased(repo)))
        return 0

    if cmd == _CHECK:
        problems = gate_errors(repo)
        if problems:
            print(f"FAIL — {len(problems)} bundle gate problem(s):")
            for p in problems:
                print(f"  - {p}")
            return 1
        print("OK — bundle renderings in sync.")
        return 0

    try:
        written = write(repo)
    except ValueError as exc:
        print(f"FAIL — {exc}")
        return 1
    print(f"rendered {len(written)} file(s)/copies from bundles.yaml.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

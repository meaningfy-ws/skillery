"""The `compare`, `accept` and `affected` subcommands (scenario-runner D-8, D-9, D-10).

Each takes the injected `Deps` (the repository and the output), reads the evidence file, the policy and
the scenario folder, and returns an exit code. `compare` and `affected` write nothing; `accept` writes
only the one scenario's `baseline.json`. Exit codes: 0 done (compare: `PASS` or `NO-BASELINE`), 1 a
verdict that is not, 2 a refusal.
"""

from collections.abc import Sequence
from pathlib import Path

from tools.scenarios import affected, approvals, baseline, compare, layout, record
from tools.scenarios.refusal import Refused
from tools.scenarios.run import Deps

POLICY = Path("tests") / "scenarios" / "policy.yaml"
SCENARIOS = Path("tests") / "scenarios"


def _judge(
    change: str, scenario_dir: str | Path, accept: str | None, deps: Deps
) -> tuple[layout.Scenario, compare.Policy, str, compare.Verdict]:
    """The scenario, the policy, its current hash and the verdict; raises `Refused` on bad input."""
    try:
        scenario = layout.load_scenario(scenario_dir)
    except (layout.LayoutError, OSError) as exc:
        raise Refused(f"REFUSED {exc}") from exc
    policy = compare.load_policy(deps.repo / POLICY)
    texts: Sequence[str] = ()
    if accept:
        accepted_change, _ = compare.parse_accept(accept)
        texts = compare.decision_texts(deps.repo, accepted_change)
    try:
        current = record.covers_hash(deps.repo, scenario.covers, scenario.path)
    except (ValueError, OSError) as exc:
        raise Refused(f"REFUSED {exc}") from exc
    records = record.finals(approvals.evidence_path(change, deps.repo), scenario.id)
    verdict = compare.compare(
        scenario.id,
        records,
        baseline.load(scenario.path),
        policy,
        current,
        scenario.limits,
        accept=accept,
        texts=texts,
    )
    return scenario, policy, current, verdict


def compare_command(change: str, scenario_dir: str | Path, accept: str | None, deps: Deps) -> int:
    try:
        verdict = _judge(change, scenario_dir, accept, deps)[3]
    except Refused as exc:
        deps.out(str(exc))
        return 2
    deps.out(verdict.line)
    return verdict.exit_code


def accept_command(
    change: str, scenario_dirs: Sequence[str | Path], accept: str | None, deps: Deps
) -> int:
    try:
        if len(scenario_dirs) != 1:
            raise Refused("REFUSED accept takes one scenario per call")
        scenario, policy, current, verdict = _judge(change, scenario_dirs[0], accept, deps)
        path = baseline.accept(scenario.path, scenario.id, verdict, current, runs=policy.runs)
    except Refused as exc:
        deps.out(str(exc))
        return 2
    deps.out(f"ACCEPTED {scenario.id} baseline {path}")
    return 0


def affected_command(root: Path | None, deps: Deps) -> int:
    found = affected.affected(deps.repo, root or deps.repo / SCENARIOS)
    for item in found:
        deps.out(f"AFFECTED {item.id} ({item.reason})")
    if not found:
        deps.out("no scenario affected")
    return 0

"""The `run` subcommand of the scenario runner (scenario-runner D-2, D-4, D-5, D-6, INV-1, INV-2).

Order of one call: refuse in CI, load the scenario, take the evidence lock, sweep leftover homes,
read the approval, then per run: login check, `started` line, scratch home, session, score, digest (a command),
measure, final record, cleanup. Every external effect goes through `Deps`, so a test stubs each one.
Exit codes: 0 all runs `ok`, 1 a run not `ok`, 2 a refusal (nothing ran, or the login is unusable).
"""

import datetime as dt
import json
import re
import subprocess
import sys
import uuid
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import TextIO

from tools.config_resolver import environment
from tools.scenarios import approvals, home, layout, measure, record, session
from tools.scenarios.refusal import Refused
from tools.trigger_run import scratch_env

REPO = Path(__file__).resolve().parents[2]
DIGEST_SCRIPT = REPO / "skills" / "session-retrospective" / "scripts" / "session_digest.py"
DEFAULT_LOGIN = Path.home() / ".claude" / ".credentials.json"
OK = "ok"
INFRA = "infra"
STOPPED = "stopped"
CI_VARIABLE = "CI"
_SCORE = re.compile(r"^score:\s*(\d+(?:\.\d+)?)\s*$", re.M)
_DECISIONS = re.compile(r"^decisions:\s*(\d+)\s*$", re.M)
_Session = Callable[[layout.Scenario, Path, float], session.SessionResult]


def run_digest(root: Path, out: Path) -> bool:
    """Run `session_digest.py` as a command over this run's transcripts; True when it exited 0."""
    cmd = [
        sys.executable,
        str(DIGEST_SCRIPT),
        "--days",
        "1",
        "--root",
        str(root),
        "--out",
        str(out),
    ]
    try:
        return subprocess.run(cmd, capture_output=True, timeout=600).returncode == 0
    except (subprocess.SubprocessError, OSError):
        return False


def cli_version() -> str:
    try:
        proc = subprocess.run(["claude", "--version"], capture_output=True, text=True, timeout=30)
        return proc.stdout.strip() or "unknown"
    except (subprocess.SubprocessError, OSError):
        return "unknown"


@dataclass
class Deps:
    """The edges of a call; tests replace them, the CLI uses the defaults."""

    repo: Path = REPO
    login: Path = DEFAULT_LOGIN
    tmp_root: Path | None = None
    home_run: home.Run = home.run_command
    session: _Session = session.run_session
    digest: Callable[[Path, Path], bool] = run_digest
    cli_version: Callable[[], str] = cli_version
    today: Callable[[], dt.date] = dt.date.today
    env: Mapping[str, str] = field(default_factory=environment)
    out: Callable[[str], None] = print
    keep: Path | None = None


@dataclass(frozen=True)
class _Batch:
    """What the runs of one call share."""

    scenario: layout.Scenario
    decision: approvals.Decision
    approval: str
    covers: str
    version: str
    handle: TextIO
    ev_path: Path


def score_run(scenario: layout.Scenario, work_home: Path) -> tuple[float | None, int | None]:
    """Run the scenario's `score` in the work folder; None when it fails or prints no `score:` line."""
    try:
        proc = subprocess.run(
            [str((scenario.path / "score").resolve())],
            cwd=work_home / "work",
            env=scratch_env(str(work_home)),
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=120,
        )
    except (subprocess.SubprocessError, OSError, UnicodeDecodeError):
        return None, None
    found = _SCORE.search(proc.stdout)
    if proc.returncode != 0 or not found:
        return None, None
    decisions = _DECISIONS.search(proc.stdout)
    return float(found.group(1)), int(decisions.group(1)) if decisions else None


def _login_tokens(home_dir: Path) -> list[str]:
    """The copied login's secrets, held in memory only to scan the transcripts for them."""
    try:
        oauth = json.loads((home_dir / ".claude" / home.CREDENTIALS).read_text()).get(
            "claudeAiOauth", {}
        )
    except (OSError, ValueError, AttributeError):
        return []
    if not isinstance(oauth, dict):
        return []
    return [
        t for t in (oauth.get("accessToken"), oauth.get("refreshToken")) if isinstance(t, str) and t
    ]


def measure_run(home_dir: Path, deps: Deps) -> dict[str, object] | None:
    """Digest and measure this run's transcripts; None when the digest failed (the run is `invalid`)."""
    out, root = home_dir / "digest", home_dir / ".claude" / "projects"
    if not deps.digest(root, out):
        return None
    tokens = _login_tokens(home_dir)
    result = measure.measure(out, root, tokens[0] if tokens else "")
    # fail closed: with no token read there was nothing to scan for, so the run cannot be trusted
    result["invalid"] = (
        result["invalid"] or not tokens or any(measure.scan_for_token(root, t) for t in tokens[1:])
    )
    result["scanned"], result["scanned_tokens"] = bool(tokens), len(tokens)
    return result


def final_status(
    result: session.SessionResult, score: float | None, measured: Mapping[str, object] | None
) -> str:
    """`ok` stays `ok` only when the score contract held and the measure found no leaked login;
    a leaked login wins over every other status."""
    if measured is not None and measured["invalid"]:
        return "invalid"
    if result.status != OK:
        return result.status
    if score is None or measured is None or measured["invalid"]:
        return "invalid"
    return "ok"


def _keep_run(work_home: Path, dest: Path, deps: Deps) -> Path | None:
    """D-33: remove the login, then keep the run's evidence at `dest`; None on no token, a scan hit or a failure."""
    tokens = _login_tokens(work_home)
    home._remove_login(work_home)
    try:
        return home.keep(work_home, dest, tokens)
    except home.HomeError as exc:
        deps.out(f"KEEP {exc}")
        return None


def _scenario_run(batch: _Batch, deps: Deps) -> tuple[str, bool]:
    """One run; returns its status and whether the batch must stop."""
    scenario, decision, approval, handle = (
        batch.scenario,
        batch.decision,
        batch.approval,
        batch.handle,
    )
    try:
        home.check_login(
            deps.login, deps.repo
        )  # before the `started` line, so a refusal uses up no run
    except home.HomeError as exc:
        raise Refused(f"REFUSED {exc}") from None
    run_id = uuid.uuid4().hex[:12]
    spent = record.spent(batch.ev_path, approval)
    cap = session.run_cap(decision.row.ceiling, spent, decision.row.cap)
    started = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    record.append_started(handle, run_id=run_id, scenario=scenario.id, approval=approval, cap=cap)
    base = {
        "run_id": run_id,
        "scenario": scenario.id,
        "covers_hash": batch.covers,
        "bundle_version": batch.version,
        "cli": deps.cli_version(),
        "approval": approval,
        "started": started,
    }
    result = session.SessionResult(INFRA)
    score: float | None = None
    decisions: int | None = None
    measured: dict[str, object] | None = None
    stop = False
    kept: Path | None = None
    try:
        with home.scratch_home(
            deps.repo,
            deps.login,
            scenario.path / "input",
            scenario.bundles,
            deps.home_run,
            deps.tmp_root,
        ) as work_home:
            result = deps.session(scenario, work_home, cap)
            try:
                if result.status == OK:
                    score, decisions = score_run(scenario, work_home)
                measured = measure_run(work_home, deps) if result.status != INFRA else None
                if deps.keep is not None:
                    kept = _keep_run(work_home, deps.keep / run_id, deps)
            except (
                Exception
            ) as exc:  # the session is paid: whatever fails here, its final line is written
                deps.out(f"INVALID the run could not be measured or kept ({type(exc).__name__})")
                measured = {**(measured or {}), "invalid": True}
        # a session with no reported cost (killed, timed out) is charged its cap, as a killed run is
        cost = result.cost if result.cost is not None else cap
    except home.HomeError as exc:
        deps.out(f"INFRA {exc}")
        cost, stop = 0.0, True
    status = (
        final_status(result, score, measured) if not (stop and result.status == INFRA) else "infra"
    )
    stop = stop or result.auth_failed or result.status == STOPPED
    m = measured or {}
    record.append_final(
        handle,
        {
            **base,
            "status": status,
            "score": score,
            "decisions": decisions,
            "models": m.get("models", {}),
            "sessions": m.get("sessions"),
            "workers": m.get("workers"),
            "review_runs": m.get("review_runs"),
            "tokens": m.get("tokens", {}),
            "marks": m.get("marks"),
            "start_tokens": m.get("start_tokens"),
            "cost_usd": cost,
            "kept": str(kept) if kept else None,
            "scanned": m.get("scanned", False),
            "scanned_tokens": m.get("scanned_tokens", 0),
        },
    )
    deps.out(f"run {run_id} {scenario.id} {status} score={score} cost={cost}")
    return status, stop


def run_command(change: str, approval: str, scenario_dir: str | Path, runs: int, deps: Deps) -> int:
    """Execute the `run` subcommand; returns the exit code."""
    try:
        if CI_VARIABLE in deps.env:
            raise Refused("REFUSED CI is set: scenarios run locally, never in CI")
        try:
            scenario = layout.load_scenario(scenario_dir)
        except (layout.LayoutError, OSError) as exc:
            raise Refused(f"REFUSED {exc}") from exc
        if runs < 1:
            raise Refused("REFUSED runs must be at least 1")
        if deps.keep is not None and deps.keep.resolve().is_relative_to(deps.repo.resolve()):
            raise Refused("REFUSED --keep must name a folder outside the repository")
        ev_path = approvals.evidence_path(change, deps.repo)
        ap_path = approvals.approvals_path(change, deps.repo)
        if not ap_path.is_file():
            raise Refused(f"REFUSED no approvals file for change {change}")
        covers = record.covers_hash(deps.repo, scenario.covers, scenario.path)
        version = (deps.repo / "VERSION").read_text().strip()
        with record.open_evidence(ev_path) as handle:
            home.sweep(deps.tmp_root)
            decision = approvals.decide(
                ap_path.read_text(),
                approval_id=approval,
                scenario=scenario.id,
                models=sorted(set(scenario.limits["roles"].values())),
                runs=runs,
                baseline_cost=None,
                spent=record.spent(ev_path, approval),
                runs_used=record.runs_used(ev_path, approval),
                today=deps.today(),
                env=deps.env,
            )
            batch = _Batch(scenario, decision, approval, covers, version, handle, ev_path)
            statuses = []
            for _ in range(runs):
                status, stop = _scenario_run(batch, deps)
                statuses.append(status)
                if stop:
                    break
    except Refused as exc:
        deps.out(str(exc))
        return 2
    return 0 if statuses and all(s == OK for s in statuses) and len(statuses) == runs else 1

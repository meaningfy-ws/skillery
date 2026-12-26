"""One `claude -p` session of a scenario (scenario-runner D-4, DEC-2, DEC-14, INV-2).

The command is an argument list, never a shell string. The session runs under the scratch home's
environment and reads nothing of the login; the process spend cap (`--max-budget-usd`) is the bound.
"""

import json
import subprocess
from dataclasses import dataclass
from pathlib import Path

from tools.scenarios.layout import Scenario
from tools.trigger_run import parse, scratch_env

STATUSES = ("ok", "error", "infra", "stopped", "invalid")
# D-32: the result event of a budget stop carries this `subtype`; the run is `stopped`.
_BUDGET_STOP = "error_max_budget_usd"
_AUTH_WORDS = ("authentication", "/login", "invalid api key", "oauth", "unauthorized")
_RESULT = "result"


@dataclass(frozen=True)
class SessionResult:
    status: str
    cost: float | None = None
    turns: int | None = None
    auth_failed: bool = False
    stdout: str = ""


def run_cap(ceiling: float, spent: float, cap: float) -> float:
    """The cap handed to one run: the smaller of the approval's remaining ceiling and the per-run cap."""
    return max(0.0, min(ceiling - spent, cap))


def build_command(scenario: Scenario, cap: float) -> list[str]:
    return [
        "claude",
        "-p",
        scenario.prompt,
        "--model",
        scenario.limits["roles"]["lead"],
        "--output-format",
        "stream-json",
        "--verbose",
        "--strict-mcp-config",
        "--max-turns",
        str(scenario.max_turns),
        "--allowedTools",
        " ".join(scenario.allowed_tools),
        "--max-budget-usd",
        f"{cap:g}",
    ]


def _result_event(stream: str) -> dict[str, object] | None:
    found = None
    for line in stream.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(event, dict) and event.get("type") == _RESULT:
            found = event
    return found


def classify(stream: str) -> SessionResult:
    """Status of a finished stream: no result event is `infra`; a budget-stop `subtype` is `stopped`;
    `is_error` is `error`; else `ok`."""
    event = _result_event(stream)
    if event is None:
        return SessionResult("infra", stdout=stream)
    parsed = parse(stream, "")
    if event.get("subtype") == _BUDGET_STOP:
        return SessionResult("stopped", parsed["cost"], parsed["turns"], False, stream)
    if event.get("is_error"):
        text = str(event.get("result", "")).lower()
        return SessionResult(
            "error",
            parsed["cost"],
            parsed["turns"],
            any(word in text for word in _AUTH_WORDS),
            stream,
        )
    return SessionResult("ok", parsed["cost"], parsed["turns"], False, stream)


def run_session(scenario: Scenario, home: Path, cap: float) -> SessionResult:
    """Run the scenario's prompt once in `<home>/work` and classify the outcome."""
    if cap <= 0:
        return SessionResult("invalid")
    home = Path(home)
    try:
        proc = subprocess.run(
            build_command(scenario, cap),
            cwd=home / "work",
            env=scratch_env(str(home)),
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=scenario.timeout_s,
        )
    except subprocess.TimeoutExpired:
        return SessionResult("infra")
    except OSError:
        return SessionResult("infra")
    return classify(proc.stdout)

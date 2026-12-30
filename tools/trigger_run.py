"""Run trigger sets against the real installed skills: one `claude -p` per query and run.

usage: trigger_run.py <scratch-home> <side> <out.jsonl> <runs> <max-turns> <workers> <set>[:<n>] ...

<scratch-home> is an isolated configuration (tests/evals/README.md, "Trigger sets on the real skills").
Each line of out.jsonl holds the set, item index, query, should_trigger, run, the Skill calls in
order, the first tool, fired, the cost, the turns and error (a failed run, which trigger_upload.py
skips). A query fires when a Skill call names the set's skill (`<skill>` or `<bundle>:<skill>`).
"""

import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import TypedDict

from tools.bundle_gen.gen import ROLE_INVENTORY
from tools.config_resolver import optional, require

REPO = Path(__file__).resolve().parents[1]
ASSISTANT = "assistant"  # the type of a transcript event that holds the model's blocks
TOOL_USE = "tool_use"  # the type of a block that calls a tool
SKILL_TOOL = "Skill"  # the tool whose call loads a skill
RESULT = "result"  # the type of the transcript's last event


class _Item(TypedDict):
    """One query of a trigger set."""

    query: str
    should_trigger: bool


class Parsed(TypedDict):
    """What `parse` reads of one transcript."""

    skills: list[str]
    first_tool: str | None
    fired: bool
    cost: float | None
    turns: int | None
    error: bool


def parse(stream: str, skill: str) -> Parsed:
    """Read a `--output-format stream-json` transcript: Skill calls, first tool, cost, turns, fired."""
    skills: list[str] = []
    first: str | None = None
    cost: float | None = None
    turns: int | None = None
    error = True
    for line in stream.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == ASSISTANT:
            for block in event["message"].get("content", []):
                if block.get("type") == TOOL_USE:
                    first = first or block["name"]
                    if block["name"] == SKILL_TOOL:
                        skills.append(block["input"].get("skill", ""))
        elif event.get("type") == RESULT:
            cost, turns = event.get("total_cost_usd"), event.get("num_turns")
            error = bool(event.get("is_error"))
    fired = any(name == skill or name.endswith(":" + skill) for name in skills)
    # error: the run failed (no result event, or an API error); it is not a miss and is not scored
    return {
        "skills": skills,
        "first_tool": first,
        "fired": fired,
        "cost": cost,
        "turns": turns,
        "error": error,
    }


def scratch_env(home: str) -> dict[str, str]:
    """The environment of a `claude -p` run under the isolated configuration `home`."""
    return {
        "PATH": require("PATH"),
        "TERM": "dumb",
        "USER": optional("USER") or "",
        "HOME": home,
        "CLAUDE_CONFIG_DIR": f"{home}/.claude",
        "XDG_CONFIG_HOME": f"{home}/xdg",
        "DO_NOT_TRACK": "1",
        "CLAUDE_CODE_SYNC_PLUGINS": "0",
        "ENABLE_CLAUDEAI_MCP_SERVERS": "false",
    }


def _eval_model() -> str:
    """The model of the `catalogue-eval` run, as the role inventory states it."""
    model: str = json.loads((REPO / ROLE_INVENTORY).read_text(encoding="utf-8"))["runs"][
        "catalogue-eval"
    ]
    return model


def run_one(home: str, max_turns: int, skill: str, query: str) -> Parsed:
    env = scratch_env(home)
    try:
        proc = subprocess.run(
            [
                "claude",
                "-p",
                query,
                "--model",
                _eval_model(),
                "--output-format",
                "stream-json",
                "--verbose",
                "--strict-mcp-config",
                "--max-turns",
                str(max_turns),
                "--allowedTools",
                "Skill Read Glob Grep",
            ],
            cwd=f"{home}/work",
            env=env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=300,
        )
    except subprocess.TimeoutExpired:
        return parse("", skill)
    return parse(proc.stdout, skill)


def main(argv: list[str]) -> None:
    home, side, out, runs, max_turns, workers = argv[:6]
    jobs: list[tuple[str, int, _Item, int]] = []
    for arg in argv[6:]:
        skill, _, n = arg.partition(":")
        items: list[_Item] = json.loads(
            (REPO / "tests/evals/triggers" / f"{skill}.json").read_text()
        )
        for i, item in enumerate(items[: int(n)] if n else items):
            jobs += [(skill, i, item, r) for r in range(int(runs))]

    def job(j: tuple[str, int, _Item, int]) -> dict[str, object]:
        skill, i, item, r = j
        res = run_one(home, int(max_turns), skill, item["query"])
        return {
            "side": side,
            "set": skill,
            "idx": i,
            "query": item["query"],
            "should_trigger": item["should_trigger"],
            "run": r,
            **res,
        }

    with ThreadPoolExecutor(int(workers)) as ex, open(out, "a") as f:
        for res in ex.map(job, jobs):
            f.write(json.dumps(res) + "\n")
            f.flush()
            print(
                res["set"],
                res["idx"],
                res["run"],
                res["fired"],
                res["skills"],
                res["cost"],
                flush=True,
            )


if __name__ == "__main__":
    main(sys.argv[1:])

"""Run trigger sets against the real installed skills: one `claude -p` per query and run.

usage: trigger_run.py <scratch-home> <side> <out.jsonl> <runs> <max-turns> <workers> <set>[:<n>] ...

<scratch-home> is an isolated configuration (tests/evals/README.md, "Trigger sets on the real skills").
Each line of out.jsonl holds the set, item index, query, should_trigger, run, the Skill calls in
order, the first tool, fired, the cost, the turns and error (a failed run, which trigger_upload.py
skips). A query fires when a Skill call names the set's skill (`<skill>` or `<bundle>:<skill>`).
"""

import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def parse(stream: str, skill: str) -> dict:
    """Read a `--output-format stream-json` transcript: Skill calls, first tool, cost, turns, fired."""
    skills, first, cost, turns, error = [], None, None, None, True
    for line in stream.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "assistant":
            for block in event["message"].get("content", []):
                if block.get("type") == "tool_use":
                    first = first or block["name"]
                    if block["name"] == "Skill":
                        skills.append(block["input"].get("skill", ""))
        elif event.get("type") == "result":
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


def scratch_env(home: str) -> dict:
    """The environment of a `claude -p` run under the isolated configuration `home`."""
    return {
        "PATH": os.environ["PATH"],
        "TERM": "dumb",
        "USER": os.environ.get("USER", ""),
        "HOME": home,
        "CLAUDE_CONFIG_DIR": f"{home}/.claude",
        "XDG_CONFIG_HOME": f"{home}/xdg",
        "DO_NOT_TRACK": "1",
        "CLAUDE_CODE_SYNC_PLUGINS": "0",
        "ENABLE_CLAUDEAI_MCP_SERVERS": "false",
    }


def run_one(home: str, max_turns: int, skill: str, query: str) -> dict:
    env = scratch_env(home)
    try:
        proc = subprocess.run(
            [
                "claude",
                "-p",
                query,
                "--model",
                "sonnet",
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
    jobs = []
    for arg in argv[6:]:
        skill, _, n = arg.partition(":")
        items = json.loads((REPO / "tests/evals/triggers" / f"{skill}.json").read_text())
        for i, item in enumerate(items[: int(n)] if n else items):
            jobs += [(skill, i, item, r) for r in range(int(runs))]

    def job(j):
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

"""Trial of merge-ready.draft.sh and the merge after it, with a stub gh that applies the real jq
filters (needs jq). Planning evidence for D-2; task 1.2 turns its cases into tests/test_merge_ready.py."""
import json, os, pathlib, subprocess, tempfile

HERE = pathlib.Path(__file__).parent
STUB = r'''#!/usr/bin/env python3
import json, os, subprocess, sys
a = sys.argv[1:]; S = os.environ["STATE"]; s = json.load(open(S))
def save(): json.dump(s, open(S, "w"))
def out(d):
    q = a[a.index("-q") + 1]
    sys.exit(subprocess.run(["jq", "-r", q], input=json.dumps(d), text=True).returncode)
if a[:2] == ["pr", "view"]:
    if s.get("gh_fails") and "statusCheckRollup" in a: sys.exit(1)
    out(s["pr"])
if a[:2] == ["run", "list"]: out(s["runs"])
if a[:2] == ["run", "watch"]:
    for r in s["runs"]:
        if str(r["databaseId"]) == a[2] and "then" in r: r["status"], r["conclusion"] = "completed", r["then"]
    save(); sys.exit(0)
if a[:2] == ["pr", "checks"]:
    if "--watch" in a: sys.exit(0 if s["checks"] else 1)
    out(s["checks"])
if a[0] == "api": out({"steps": [0] * s["steps"]})
if a[:2] == ["pr", "merge"]:
    if a[a.index("--match-head-commit") + 1] != s.get("now", s["pr"]["headRefOid"]): sys.exit(1)
    s["merged"] = a; save(); sys.exit(0)
sys.exit(9)
'''
def git(d, *a): return subprocess.run(["git", "-C", d, "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True, text=True).stdout.strip()

tmp = tempfile.mkdtemp(); b = pathlib.Path(tmp, "bin"); b.mkdir()
(b / "gh").write_text(STUB); (b / "gh").chmod(0o755)
repo = str(pathlib.Path(tmp, "r")); os.mkdir(repo); git(repo, "init", "-q"); git(repo, "remote", "add", "origin", repo)
note = pathlib.Path(repo, "openspec/changes/x/handover.md"); note.parent.mkdir(parents=True); pathlib.Path(repo, "sub").mkdir()
def commit(p, t): pathlib.Path(repo, p).write_text(t); git(repo, "add", "-A"); git(repo, "commit", "-qm", t); return git(repo, "rev-parse", "HEAD")
commit("sub/a", "a"); gate = commit("src.py", "1"); noted = commit("openspec/changes/x/handover.md", "n"); moved = commit("src.py", "2")
R = lambda c, **k: {"databaseId": 1, "status": "completed", "conclusion": c, **k}
Q = lambda then: {"databaseId": 2, "status": "queued", "conclusion": "", "then": then}
P = [{"bucket": "pass"}]
JOB = {"conclusion": "FAILURE", "detailsUrl": "https://github.com/o/r/actions/runs/1/job/2"}
ci, lg = ["ci", "1"], ["local-gates", "1", gate, "x"]
cases = [
 ("ci success", ci, dict(runs=[R("success")]), 1), ("ci queued->success", ci, dict(runs=[Q("success")]), 1),
 ("ci queued->failure, scan green", ci, dict(runs=[Q("failure")]), 0), ("ci success+skipped", ci, dict(runs=[R("success"), R("skipped")]), 1),
 ("ci cancelled", ci, dict(runs=[R("cancelled")]), 0), ("ci no run", ci, dict(runs=[]), 0), ("ci no check", ci, dict(runs=[R("success")], checks=[]), 0),
 ("ci red third-party", ci, dict(runs=[R("success")], checks=[{"bucket": "fail"}]), 0), ("ci head moved", ci, dict(runs=[R("success")], now="zzz"), 0),
 ("ci empty sha", ci, dict(runs=[R("success")], head=""), 0),
 ("lg note only", lg, {}, 1), ("lg code moved", lg, dict(head=moved), 0), ("lg code moved, from subfolder", lg, dict(head=moved, cwd="sub"), 0),
 ("lg billing", lg, dict(roll=[JOB], steps=0), 1), ("lg real red job", lg, dict(roll=[JOB], steps=9), 0),
 ("lg red status, no url", lg, dict(roll=[{"state": "FAILURE", "targetUrl": ""}]), 0), ("lg review required", lg, dict(review="REVIEW_REQUIRED"), 0),
 ("lg gh fails", lg, dict(gh_fails=True), 0), ("lg unknown gate sha", ["local-gates", "1", "dead", "x"], {}, 0), ("usage", ["ci"], {}, 0),
]
bad = 0
for name, args, o, want in cases:
    st = {"pr": {"headRefOid": o.get("head", noted), "reviewDecision": o.get("review", ""), "statusCheckRollup": o.get("roll", [])},
          "runs": o.get("runs", []), "checks": o.get("checks", P), "steps": o.get("steps", 0), "gh_fails": o.get("gh_fails")}
    if "now" in o: st["now"] = o["now"]
    f = pathlib.Path(tmp, "s.json"); f.write_text(json.dumps(st))
    line = 'sha=$(bash "$0" "$@") && gh pr merge 1 --match-head-commit "$sha" --merge --delete-branch'
    p = subprocess.run(["bash", "-c", line, str(HERE / "merge-ready.draft.sh"), *args], cwd=pathlib.Path(repo, o.get("cwd", ".")), capture_output=True, text=True,
                       env={**os.environ, "PATH": f"{b}:{os.environ['PATH']}", "STATE": str(f), "RUN_WAIT": "0"})
    got = "merged" in json.loads(f.read_text()); ok = got == bool(want) and (p.returncode == 0) == bool(want); bad += not ok
    print("ok  " if ok else "FAIL", name, "| rc", p.returncode, "|", p.stderr.strip()[:110])
print("failures:", bad)

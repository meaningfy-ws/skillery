"""Token anatomy of Claude Code sessions since a date: fixed load, cache behaviour, subagents.

Usage: python3 -I token_anatomy.py [SINCE=YYYY-MM-DD] [ROWS_OUT.json]
Reads ~/.claude/projects/**/*.jsonl; writes nothing unless ROWS_OUT is given.
"""
import json, sys, os, glob, statistics as st
from datetime import datetime

SINCE = sys.argv[1] if len(sys.argv) > 1 else "2026-12-10"
ROOT = os.path.expanduser("~/.claude/projects")
COLD_CW = 20000          # a cache write this large after call 1 = context re-written
GAP_S = 300              # 5-minute cache window

def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()

rows = []
for path in glob.glob(f"{ROOT}/**/*.jsonl", recursive=True):
    if datetime.fromtimestamp(os.path.getmtime(path)).strftime("%Y-%m-%d") < SINCE:
        continue
    rel = os.path.relpath(path, ROOT)
    proj = rel.split("/")[0].replace("-home-lps-work-workspace-charm-", "").replace("-home-lps", "~")
    if proj.startswith("-tmp"):
        proj = "tmp-scratch"
    kind = "sub" if "/subagents/" in rel else "main"
    calls, seen, comp, tools_chars, sys_chars = [], set(), {}, 0, 0
    with open(path, errors="replace") as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except Exception:
                continue
            t = r.get("type")
            if t == "assistant":
                m = r.get("message", {})
                mid = m.get("id") or r.get("requestId")
                u = m.get("usage")
                if not u or mid in seen:
                    continue
                seen.add(mid)
                cc = u.get("cache_creation") or {}
                calls.append(dict(t=ts(r["timestamp"]), model=m.get("model", "?"),
                                  i=u.get("input_tokens", 0) or 0,
                                  cw=u.get("cache_creation_input_tokens", 0) or 0,
                                  cw1h=cc.get("ephemeral_1h_input_tokens", 0) or 0,
                                  cr=u.get("cache_read_input_tokens", 0) or 0,
                                  o=u.get("output_tokens", 0) or 0))
            elif t == "attachment" and not calls:
                a = r.get("attachment", {})
                k = a.get("type")
                if k in ("skill_listing", "instructions", "deferred_tools_delta",
                         "mcp_instructions_delta", "agent_listing_delta"):
                    comp[k] = comp.get(k, 0) + len(json.dumps({x: y for x, y in a.items() if x != "type"}))
            elif t == "api-request-shape" and not tools_chars:
                sh = r.get("shape", {})
                tools_chars = len(json.dumps(sh.get("tools", [])))
                sys_chars = len(json.dumps(sh.get("system", [])))
    calls = [c for c in calls if c["model"] != "<synthetic>"]
    if not calls:
        continue
    calls.sort(key=lambda c: c["t"])
    first = calls[0]
    cold = []
    for prev, c in zip(calls, calls[1:]):
        if c["cw"] >= COLD_CW:
            cold.append(dict(cw=c["cw"], gap=c["t"] - prev["t"]))
    rows.append(dict(path=rel, proj=proj, kind=kind, model=first["model"], n=len(calls),
                     start=first["i"] + first["cw"] + first["cr"],
                     start_cw=first["cw"], start_cr=first["cr"],
                     i=sum(c["i"] for c in calls), cw=sum(c["cw"] for c in calls),
                     cw1h=sum(c["cw1h"] for c in calls),
                     cr=sum(c["cr"] for c in calls), o=sum(c["o"] for c in calls),
                     ctx_med=st.median(c["i"] + c["cw"] + c["cr"] for c in calls),
                     ctx_max=max(c["i"] + c["cw"] + c["cr"] for c in calls),
                     cold=cold, comp=comp, tools_chars=tools_chars, sys_chars=sys_chars,
                     day=datetime.fromtimestamp(first["t"]).strftime("%m-%d")))

if len(sys.argv) > 2:  # optional: per-session rows for further analysis
    json.dump(rows, open(sys.argv[2], "w"))

def ieq(r):  # input-token equivalents at list-price multipliers: write 5m 1.25, write 1h 2.0, read 0.1
    return r["i"] + 1.25 * (r["cw"] - r["cw1h"]) + 2.0 * r["cw1h"] + 0.1 * r["cr"]

def pct(a, b):
    return f"{100 * a / b:.0f}%" if b else "-"

print(f"sessions since {SINCE}: {sum(r['kind']=='main' for r in rows)} main, {sum(r['kind']=='sub' for r in rows)} subagent")
tot = sum(ieq(r) for r in rows)
print(f"total input-equivalent tokens: {tot/1e6:.1f}M; output tokens: {sum(r['o'] for r in rows)/1e6:.2f}M")

print("\n== by kind")
for k in ("main", "sub"):
    rs = [r for r in rows if r["kind"] == k]
    if not rs:
        continue
    print(f"{k}: n={len(rs)} start ctx median={st.median(r['start'] for r in rs)/1e3:.1f}k "
          f"p90={sorted(r['start'] for r in rs)[int(.9*len(rs))]/1e3:.1f}k; "
          f"median ctx/call={st.median(r['ctx_med'] for r in rs)/1e3:.0f}k; "
          f"share of input-eq={pct(sum(ieq(r) for r in rs), tot)}")

print("\n== where input-equivalent tokens go (all sessions)")
cw5 = sum(1.25 * (r['cw'] - r['cw1h']) for r in rows); cw1 = sum(2.0 * r['cw1h'] for r in rows)
cr = sum(0.1 * r['cr'] for r in rows); ii = sum(r['i'] for r in rows)
print(f"cache write 5m: {pct(cw5, tot)}  cache write 1h: {pct(cw1, tot)}  cache read: {pct(cr, tot)}  uncached input: {pct(ii, tot)}")

print("\n== start-up load (first call) as share of cache writes")
sw = sum(1.25 * r['start_cw'] for r in rows)
print(f"first-call writes: {pct(sw, cw5 + cw1)} of all cache-write cost; "
      f"main {pct(sum(1.25*r['start_cw'] for r in rows if r['kind']=='main'), cw5+cw1)}, "
      f"sub {pct(sum(1.25*r['start_cw'] for r in rows if r['kind']=='sub'), cw5+cw1)}")

print("\n== cold re-writes after call 1 (cw >= 20k)")
allc = [c for r in rows for c in r["cold"]]
gapc = [c for c in allc if c["gap"] >= GAP_S]
print(f"count={len(allc)} tokens={sum(c['cw'] for c in allc)/1e6:.2f}M ({pct(1.25*sum(c['cw'] for c in allc), cw5+cw1)} of write cost); "
      f"after a gap >= 5 min: {len(gapc)} ({sum(c['cw'] for c in gapc)/1e6:.2f}M)")

print("\n== main-session first-turn composition (chars, median over sessions that record it)")
ms = [r for r in rows if r["kind"] == "main" and r["tools_chars"]]
for k in ("tools_chars", "sys_chars"):
    print(f"  {k}: {st.median(r[k] for r in ms)/1e3:.1f}k chars  (n={len(ms)})")
for k in ("skill_listing", "instructions", "agent_listing_delta", "deferred_tools_delta", "mcp_instructions_delta"):
    v = [r["comp"].get(k, 0) for r in rows if r["kind"] == "main"]
    print(f"  {k}: {st.median(v)/1e3:.1f}k chars")
ss = [r for r in rows if r["kind"] == "sub"]
if ss:
    print("subagent first-turn composition (median chars):")
    for k in ("skill_listing", "instructions", "agent_listing_delta", "deferred_tools_delta", "mcp_instructions_delta"):
        print(f"  {k}: {st.median(r['comp'].get(k, 0) for r in ss)/1e3:.1f}k")

print("\n== by project (input-eq share, sessions, median start)")
by = {}
for r in rows:
    by.setdefault(r["proj"], []).append(r)
for p, rs in sorted(by.items(), key=lambda kv: -sum(ieq(r) for r in kv[1]))[:10]:
    print(f"  {p:28s} {pct(sum(ieq(r) for r in rs), tot):>4s}  n={len(rs):3d}  start med={st.median(r['start'] for r in rs)/1e3:.0f}k")

print("\n== by model (input-eq share)")
bm = {}
for r in rows:
    bm.setdefault((r["kind"], r["model"]), []).append(r)
for (k, m), rs in sorted(bm.items(), key=lambda kv: -sum(ieq(r) for r in kv[1])):
    print(f"  {k:4s} {m:28s} {pct(sum(ieq(r) for r in rs), tot):>4s} n={len(rs)} start med={st.median(r['start'] for r in rs)/1e3:.0f}k")

print("\n== by day (main sessions: n, median start)")
bd = {}
for r in rows:
    if r["kind"] == "main":
        bd.setdefault(r["day"], []).append(r)
for d, rs in sorted(bd.items()):
    print(f"  {d} n={len(rs):3d} start med={st.median(r['start'] for r in rs)/1e3:.1f}k")

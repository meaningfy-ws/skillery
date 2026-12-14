"""Classify every large cache write after a session's first call by what preceded it."""
import json, sys, os, glob
from collections import Counter, defaultdict
from datetime import datetime

SINCE = sys.argv[1] if len(sys.argv) > 1 else "2026-12-10"
ROOT = os.path.expanduser("~/.claude/projects")
BIG = 20000

def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()

cls, toks, examples = Counter(), Counter(), defaultdict(list)
for path in glob.glob(f"{ROOT}/**/*.jsonl", recursive=True):
    if datetime.fromtimestamp(os.path.getmtime(path)).strftime("%Y-%m-%d") < SINCE:
        continue
    kind = "sub" if "/subagents/" in path else "main"
    seen, prev, marks, biggest_result = set(), None, set(), 0
    for line in open(path, errors="replace"):
        try:
            r = json.loads(line)
        except Exception:
            continue
        t = r.get("type")
        if t == "system" and r.get("subtype") == "compact_boundary":
            marks.add("compaction")
        elif t == "attachment":
            k = r.get("attachment", {}).get("type")
            if k in ("deferred_tools_delta", "mcp_instructions_delta", "agent_listing_delta", "skill_listing"):
                marks.add("tools/listing changed")
        elif t == "user":
            c = r.get("message", {}).get("content")
            if isinstance(c, list):
                for b in c:
                    if isinstance(b, dict) and b.get("type") == "tool_result":
                        biggest_result = max(biggest_result, len(json.dumps(b.get("content"))))
            if r.get("isCompactSummary"):
                marks.add("compaction")
        elif t == "assistant":
            m = r.get("message", {})
            u, mid = m.get("usage"), m.get("id")
            if not u or mid in seen or m.get("model") == "<synthetic>":
                continue
            seen.add(mid)
            cur = dict(t=ts(r["timestamp"]), model=m.get("model"),
                       cw=u.get("cache_creation_input_tokens", 0) or 0,
                       cr=u.get("cache_read_input_tokens", 0) or 0,
                       i=u.get("input_tokens", 0) or 0)
            if prev and cur["cw"] >= BIG:
                prev_ctx = prev["cw"] + prev["cr"] + prev["i"]
                lost = prev_ctx - cur["cr"]          # prefix tokens that had to be re-written
                gap = cur["t"] - prev["t"]
                if lost < 5000:
                    c = "new content (prefix kept)"
                    c += ": tool result >40k chars" if biggest_result > 40000 else ""
                elif "compaction" in marks:
                    c = "compaction"
                elif cur["model"] != prev["model"]:
                    c = "model switch"
                elif gap >= 3600:
                    c = "gap >= 1h" + (" (+listing re-sent)" if "tools/listing changed" in marks else "")
                elif "tools/listing changed" in marks:
                    c = "tools/listing changed, no long gap"
                elif gap >= 300:
                    c = "gap 5-60 min"
                else:
                    c = "prefix lost, no marker"
                key = (kind, c)
                cls[key] += 1
                toks[key] += cur["cw"]
                if len(examples[key]) < 2:
                    examples[key].append(f"{os.path.relpath(path, ROOT)[:70]} gap={gap:.0f}s lost={lost} cw={cur['cw']}")
            if prev is None or True:
                prev = cur
            marks, biggest_result = set(), 0

tot = sum(toks.values())
for key, n in sorted(cls.items(), key=lambda kv: -toks[kv[0]]):
    print(f"{key[0]:4s} {key[1]:42s} n={n:4d} tokens={toks[key]/1e6:5.2f}M ({100*toks[key]/tot:4.1f}%)")
    for e in examples[key]:
        print("       e.g.", e)

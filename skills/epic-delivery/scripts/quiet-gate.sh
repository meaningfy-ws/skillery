#!/usr/bin/env bash
# quiet-gate.sh <log> <cmd...>
# Runs <cmd>, writes all its output to <log> (overwritten) and prints one verdict line:
#   PASS|FAIL <cmd> @<sha7>[+dirty] log:<log>   (FAIL ... timeout when QUIET_GATE_TIMEOUT, default 1800 s, passes)
# On FAIL, at most 20 failure lines follow (grep -a), or the last 20 lines of the log when none match.
# Exit code mirrors the command (124 on timeout, 137 when KILL was needed); 2 on usage. Never prints more than 25 lines.
set -uo pipefail
[ "$#" -ge 2 ] || { echo "usage: see the header" >&2; exit 2; }
log=$1; shift
cmd="$*"
# The printed command is one line of at most 200 characters (INV-4); the log path likewise.
shown=${cmd//$'\n'/ }
shown=${shown:0:200}
logshown=${log//$'\n'/ }
logshown=${logshown:0:200}
mkdir -p "$(dirname -- "$log")"

sha=$(git rev-parse --short=7 HEAD 2>/dev/null || echo unknown)
[ -z "$(git status --porcelain 2>/dev/null)" ] || sha="$sha+dirty"

timeout -k 5 "${QUIET_GATE_TIMEOUT:-1800}" "$@" >"$log" 2>&1 </dev/null
rc=$?

if [ "$rc" -eq 0 ]; then
  echo "PASS $shown @$sha log:$logshown"
  exit 0
fi
# 124: TERM was enough; 137: KILL was needed after the 5 s grace. Both are the timeout.
if [ "$rc" -eq 124 ] || [ "$rc" -eq 137 ]; then
  echo "FAIL $shown @$sha log:$logshown timeout"
else
  echo "FAIL $shown @$sha log:$logshown"
fi
# cut -c bounds each line so a minified or binary line cannot flood the caller.
if grep -a -q -E 'FAILED|FAIL|Error|panic|Traceback|not ok|assert' "$log"; then
  grep -a -E 'FAILED|FAIL|Error|panic|Traceback|not ok|assert' "$log" | head -n 20
else
  tail -n 20 "$log"
fi | LC_ALL=C tr -d '\000' | LC_ALL=C cut -c1-300
exit "$rc"

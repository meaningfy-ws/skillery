#!/usr/bin/env bash
# merge-ready.sh ci <pr> | merge-ready.sh local-gates <pr> <gate-sha> <change-id>
# Reads only. Prints the head commit that may be merged and exits 0; exits 1 with the reason, 2 on usage.
set -euo pipefail
refuse() { echo "not ready to merge: $1" >&2; exit 1; }
mode=${1:-} pr=${2:-} gate=${3:-} id=${4:-}
case "$mode:$#" in ci:2 | local-gates:4) ;; *) echo "usage: see the header" >&2; exit 2 ;; esac
sha=$(gh pr view "$pr" --json headRefOid -q .headRefOid)
[ -n "$sha" ] || refuse "the pull request has no head commit"

if [ "$mode" = ci ]; then
  runs() { gh run list --commit "$sha" --limit 100 --json databaseId,status,conclusion -q "$1"; }
  [ "$(runs length)" != 0 ] || sleep "${RUN_WAIT:-60}" # one second look for a run not yet registered
  runs '.[] | select(.status != "completed") | .databaseId' | xargs -r -n1 gh run watch >/dev/null || true
  gh pr checks "$pr" --watch >/dev/null || true
  # The waits prove nothing; only these two confirmations do.
  [ "$(runs 'length > 0 and all(.[]; .status == "completed" and (.conclusion | IN("success", "skipped", "neutral")))')" = true ] ||
    refuse "no workflow run on $sha, or one that did not succeed"
  [ "$(gh pr checks "$pr" --json bucket -q 'length > 0 and all(.[]; .bucket == "pass" or .bucket == "skipping")')" = true ] ||
    refuse "no check, or one that did not pass"
  echo "$sha"
  exit 0
fi

git fetch -q origin "$sha"
git diff --quiet "$gate" "$sha" -- ':(top)' ":(top,exclude)openspec/changes/$id/handover.md" ||
  refuse "files changed since the gates ran on $gate"
review=$(gh pr view "$pr" --json reviewDecision -q .reviewDecision)
case "$review" in "" | APPROVED) ;; *) refuse "a required review is missing ($review)" ;; esac
red=$(gh pr view "$pr" --json statusCheckRollup -q '.statusCheckRollup[]
  | select((.conclusion // .state) | IN("FAILURE", "ERROR", "TIMED_OUT", "ACTION_REQUIRED", "STARTUP_FAILURE", "CANCELLED"))
  | (.conclusion // .state) + "|" + ([.detailsUrl, .targetUrl, "unknown"] | map(select(. != null and . != "")) | first)')
for entry in $red; do
  url=${entry#*|}
  # A cancelled check is red even with no step; only a failure may be a job that never started.
  [ "${entry%%|*}" = FAILURE ] || refuse "red check: $url"
  [[ $url =~ /actions/runs/[0-9]+/job/([0-9]+) ]] || refuse "red check: $url"
  steps=$(gh api "repos/{owner}/{repo}/actions/jobs/${BASH_REMATCH[1]}" -q '.steps | length')
  [ "$steps" = 0 ] || refuse "red check: $url" # no step: the job never started (billing)
done
echo "$sha"

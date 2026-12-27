#!/usr/bin/env bash
# merge-ready.sh ci <pr> | merge-ready.sh local-gates <pr> <gate-sha> <change-id>
# Reads only. Prints the head commit that may be merged and exits 0; exits 1 with the reason, 2 on usage.
set -euo pipefail
refuse() { echo "not ready to merge: $1" >&2; exit 1; }
mode=${1:-} pr=${2:-} gate=${3:-} id=${4:-}
case "$mode:$#" in ci:2 | local-gates:[234]) ;; *) echo "usage: see the header" >&2; exit 2 ;; esac
if [ "$mode" = local-gates ]; then # a missing or malformed verdict is a refusal, never a usage error
  [ -n "$gate" ] || refuse "no verdict was given: the gate sha is missing"
  [[ $gate =~ ^[0-9a-fA-F]{7,40}$ ]] || refuse "the gate sha '$gate' is not 7 to 40 hexadecimal characters (a +dirty verdict gates nothing)"
  [[ $id =~ ^[a-z0-9-]+$ ]] || refuse "the change id '$id' does not match ^[a-z0-9-]+\$"
  git cat-file -e "$gate^{commit}" 2>/dev/null || refuse "the gate commit $gate is not in the local history (rebased?): run the full gates again"
fi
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

git fetch -q origin "$sha" 2>/dev/null || refuse "cannot fetch $sha"
# The note moves with its change: when the head has no open folder, it is in the newest archived one (#1134).
file=openspec/changes/$id/handover.md
if ! git cat-file -e "$sha:openspec/changes/$id" 2>/dev/null; then
  folder=$(git ls-tree --full-tree --name-only "$sha" openspec/changes/archive/ |
    grep -E "/[0-9]{4}-[0-9]{2}-[0-9]{2}-$id\$" | tail -n 1) || folder=
  file=${folder:-openspec/changes/$id}/handover.md
fi
# The exclude below also hides everything under a directory or symlink of the note's name (INV-1):
# the note's entry in the head tree, when present, must be a regular file.
note=$(git ls-tree --full-tree "$sha" -- "$file") || refuse "cannot read the head tree $sha"
[ -z "$note" ] || [[ $note == "100644 blob "* ]] || refuse "$file is not a regular file in $sha"
# A note with a question still under `## Open` is no merge (INV-3); a note without that section is not a stage note.
if [ -n "$note" ]; then
  open=$(git show "$sha:$file" |
    awk '{sub(/[ \t\r]+$/, "")} /^## /{on = ($0 == "## Open"); next} on && NF {print}' | tr '\n' ' ')
  open=${open%% }
  shopt -s nocasematch
  [[ -z $open || $open == none || $open == none. ]] || refuse "the hand-over note has an open question under ## Open: $open"
  shopt -u nocasematch
fi
git diff --quiet "$gate" "$sha" -- ':(top)' ":(top,exclude)openspec/changes/$id/handover.md" \
  ":(top,exclude)$file" ":(top,exclude)docs/development/roadmap.html" ||
  refuse "files changed since the gates ran on $gate"
# The note feeds the generated roadmap page, which the exclusion above lets through: it must be what the
# generator makes from the head tree, else develop goes red (run `make roadmap`, commit it with the note).
if git cat-file -e "$sha:tools/roadmap/__main__.py" 2>/dev/null; then
  tree=$(mktemp -d) && trap 'rm -rf "$tree"' EXIT
  git archive "$sha" | tar -x -C "$tree"
  page=$tree/docs/development/roadmap.html
  cp "$page" "$tree/page.head" 2>/dev/null || :
  py=${PYTHON:-} venv=$(git rev-parse --show-toplevel)/.venv/bin/python # the repo's own interpreter has its dependencies
  [ -x "$venv" ] || venv=${venv%/bin/python}/Scripts/python.exe # a venv made on Windows
  # On Windows `python3` may be the Store stub, which runs nothing: then `python`.
  [ -n "$py" ] || { [ -x "$venv" ] && py=$venv || { python3 -c '' 2>/dev/null && py=python3 || py=python; }; }
  (cd "$tree" && "$py" -m tools.roadmap >/dev/null 2>&1) || refuse "the roadmap generator failed on $sha: run make roadmap"
  [ ! -e "$tree/page.head" ] && [ ! -e "$page" ] || cmp -s "$tree/page.head" "$page" ||
    refuse "the roadmap page is stale at $sha: run make roadmap and commit the page with the note"
fi
review=$(gh pr view "$pr" --json reviewDecision -q .reviewDecision)
case "$review" in "" | APPROVED) ;; *) refuse "a required review is missing ($review)" ;; esac
# CI state is advisory under local-gates: reported, never a reason to refuse.
ci=$(gh pr view "$pr" --json statusCheckRollup -q '.statusCheckRollup
  | if length == 0 then "none"
    elif any(.[]; (.conclusion // .state) | IN("FAILURE", "ERROR", "TIMED_OUT", "ACTION_REQUIRED", "STARTUP_FAILURE", "CANCELLED")) then "red"
    elif any(.[]; ((.status // "COMPLETED") != "COMPLETED") or ((.state // "") | IN("PENDING", "EXPECTED"))) then "pending"
    else "green" end' 2>/dev/null) || ci=none
echo "ci: ${ci:-none} (advisory)" >&2
echo "$sha"

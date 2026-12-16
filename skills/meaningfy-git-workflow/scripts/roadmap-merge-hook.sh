#!/bin/sh
# Keeps the generated roadmap pages fresh across a local merge (D-25). Usage: roadmap-merge-hook.sh <hook> [args]
#   pre-merge-commit  run the generator; a generator error aborts the merge commit
#   post-merge        after an automatic merge commit, amend it with the regenerated pages
#   pre-commit        while a merge is being concluded by hand, regenerate and stage the pages
# Fast-forwards, rebases and ordinary commits are left alone.
set -eu

hook="${1:-}"
pages="docs/development/roadmap.md docs/development/roadmap.html"

cd "$(git rev-parse --show-toplevel)"

regenerate() {
    if [ -x .venv/bin/python ]; then py=.venv/bin/python; else py=python3; fi
    "$py" -m tools.roadmap
}

case "$hook" in
pre-merge-commit)
    regenerate
    ;;
pre-commit)
    git rev-parse -q --verify MERGE_HEAD >/dev/null || exit 0
    regenerate
    # shellcheck disable=SC2086
    git add $pages
    ;;
post-merge)
    git rev-parse -q --verify HEAD^2 >/dev/null || exit 0
    [ "$(git rev-parse -q --verify ORIG_HEAD || true)" = "$(git rev-parse HEAD^1)" ] || exit 0
    regenerate
    # shellcheck disable=SC2086
    [ -n "$(git status --porcelain -- $pages)" ] || exit 0
    # shellcheck disable=SC2086
    git add $pages
    # `git commit --amend` refuses while git still holds the merge state (git 2.43), so the same
    # merge commit is rewritten with plumbing: same parents, message and author, the fresh tree.
    parents=$(git rev-list --parents -n 1 HEAD | cut -d' ' -f2- | sed 's/\([0-9a-f]\{1,\}\)/-p \1/g')
    GIT_AUTHOR_NAME=$(git log -1 --format=%an HEAD)
    GIT_AUTHOR_EMAIL=$(git log -1 --format=%ae HEAD)
    GIT_AUTHOR_DATE=$(git log -1 --format=%aI HEAD)
    export GIT_AUTHOR_NAME GIT_AUTHOR_EMAIL GIT_AUTHOR_DATE
    # shellcheck disable=SC2086
    new=$(git log -1 --format=%B HEAD | git commit-tree "$(git write-tree)" $parents)
    git update-ref -m "post-merge: roadmap pages regenerated" HEAD "$new"
    ;;
*)
    echo "usage: roadmap-merge-hook.sh pre-merge-commit|post-merge|pre-commit" >&2
    exit 2
    ;;
esac

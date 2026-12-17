#!/bin/sh
# Prepares a worktree to run the gates (branch-discipline D-6, roadmap-lead D-25). Run it from a worktree.
#   - links .venv and node_modules from the main checkout (the first `git worktree list` entry)
#   - configures the roadmap merge driver in the shared git config
#   - installs the three roadmap merge hooks in the shared hooks directory
# Idempotent. Never runs `make install`; a foreign hook is left untouched and the line to add is printed.
set -eu

DRIVER=skills/meaningfy-git-workflow/scripts/roadmap-merge-driver.sh
HOOK_SCRIPT=skills/meaningfy-git-workflow/scripts/roadmap-merge-hook.sh
MARKER="# skillery: roadmap merge hook"
HOOKS="pre-merge-commit post-merge pre-commit"

top="$(git rev-parse --show-toplevel)"
main="$(git worktree list --porcelain | sed -n '1s/^worktree //p')"

link_from_main() {
    name="$1"
    [ "$top" != "$main" ] || return 0
    [ -e "$main/$name" ] || return 0
    [ -e "$top/$name" ] || [ -L "$top/$name" ] || ln -s "$main/$name" "$top/$name"
}

configure_driver() {
    git config merge.roadmap.name "Roadmap pages: keep ours, regenerate at merge"
    git config merge.roadmap.driver "sh $DRIVER %O %A %B"
}

hooks_dir() {
    configured="$(git config --get core.hooksPath || true)"
    if [ -n "$configured" ]; then
        case "$configured" in
        /*) printf '%s\n' "$configured" ;;
        *) printf '%s\n' "$top/$configured" ;;
        esac
    else
        common="$(git rev-parse --git-common-dir)"
        case "$common" in
        /*) printf '%s/hooks\n' "$common" ;;
        *) printf '%s/%s/hooks\n' "$top" "$common" ;;
        esac
    fi
}

hook_text() {
    printf '#!/bin/sh\n%s\n' "$MARKER"
    printf 'script="$(git rev-parse --show-toplevel)/%s"\n' "$HOOK_SCRIPT"
    printf '[ -x "$script" ] || exit 0\n'
    printf 'exec "$script" %s "$@"\n' "$1"
}

install_hook() {
    name="$1"
    path="$2/$name"
    if [ -e "$path" ] && ! grep -qF "$MARKER" "$path"; then
        echo "hook $name exists and is not ours; add this line to it:"
        echo "  \"\$(git rev-parse --show-toplevel)/$HOOK_SCRIPT\" $name \"\$@\""
        return 0
    fi
    new="$(hook_text "$name")"
    if [ ! -e "$path" ] || [ "$(cat "$path")" != "$new" ]; then
        printf '%s\n' "$new" >"$path"
    fi
    [ -x "$path" ] || chmod +x "$path"
}

main_venv() {
    [ -d "$main/.venv" ] || { echo "no .venv in the main checkout ($main): run make install in the main checkout" >&2; exit 1; }
}

main_venv
link_from_main .venv
link_from_main node_modules
configure_driver
dir="$(hooks_dir)"
mkdir -p "$dir"
for hook in $HOOKS; do
    install_hook "$hook" "$dir"
done

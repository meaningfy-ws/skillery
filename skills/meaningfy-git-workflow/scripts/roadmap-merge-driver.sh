#!/bin/sh
# Git merge driver for the generated roadmap pages: usage roadmap-merge-driver.sh %O %A %B
# Keeps the current side (%A, left untouched) and reports a clean merge. The pages are regenerated
# by the pre-merge-commit hook (pre-merge-commit-roadmap.sh) once every input is merged.
set -eu

[ "$#" -eq 3 ] || { echo "usage: roadmap-merge-driver.sh %O %A %B" >&2; exit 2; }
exit 0

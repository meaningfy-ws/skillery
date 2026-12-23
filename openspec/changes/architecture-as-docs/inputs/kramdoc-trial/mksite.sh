#!/bin/sh
# usage: sh mksite.sh <converted dir>   lays the ten pages out by D-12 and commits them
set -e
cd /tmp/aad-kramdoc
P=site/docs/modules/ROOT/pages
I=site/docs/modules/ROOT/images/development
mkdir -p $P $I
(cd $1 && find . -name '*.adoc' ! -name probe.adoc) | while read -r f; do
  t=$P/${f#./}
  case $t in */README.adoc) t=${t%README.adoc}index.adoc ;; esac
  mkdir -p "$(dirname $t)"
  cp "$1/$f" "$t"
done
cp /home/lps/orca/workspaces/agent-skills/architecture-as-docs/docs/development/catalogue-architecture.class.svg $I/
cd site
[ -d .git ] || git init -q
git add -A
git -c user.name=spike -c user.email=spike@example.invalid commit -qm spike || true

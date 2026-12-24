#!/bin/sh
# whole-set rehearsal: pre-process, kramdoc, post-process, Antora build
set -e
cd /tmp/aad-kramdoc
R=/home/lps/orca/workspaces/agent-skills/architecture-as-docs
python3 -I -B fix.py pre $R all/in
docker run --rm --user $(id -u):$(id -g) -v /tmp/aad-kramdoc:/work -w /work/all/in aad-kramdoc:local sh -c 'find . -name "*.md" | while read -r f; do mkdir -p "/work/all/adoc/$(dirname "$f")"; kramdoc --wrap preserve -o "/work/all/adoc/${f%.md}.adoc" "$f"; done'
python3 -I -B fix.py post $R all/adoc all/site/docs/modules/ROOT/pages all/site/docs/modules/ROOT/images
cp site/docs/antora.yml all/site/docs/
cp site/playbook.yml site/package.json site/.gitignore all/site/
cd all/site
[ -d .git ] || git init -q
git add -A
git -c user.name=spike -c user.email=spike@example.invalid commit -qm spike || true
[ -e node_modules ] || ln -s ../../site/node_modules node_modules
../../site/node_modules/.bin/antora --log-failure-level=warn --log-format=pretty playbook.yml > ../../antora-all.log 2>&1 && echo antora exit=0 || echo antora exit=1

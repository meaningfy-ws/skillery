#!/usr/bin/env bash
# scaffold.sh — render the project-setup templates into a target repo.
#
# Idempotent: re-runnable to pick up template changes. Never overwrites an existing
# file without asking (use --force to overwrite, --skip-existing for CI/non-interactive).
# This handles the MECHANICAL skeleton; judgement-heavy content (filling EPICs, real
# import-linter tiers, doc prose, archetype entrypoints) is the agent's job afterwards —
# see the references/.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TPL="$SCRIPT_DIR/../assets/templates"

# ---- defaults -------------------------------------------------------------
PACKAGE="" ; PROJECT_NAME="" ; SLUG="" ; PYVER="3.12"
ORG="meaningfy-ws" ; BRANCH="develop" ; DESC="" ; YEAR="$(date +%Y)"
ARCHETYPE="product" ; ARCHETYPE_SET=0 ; TARGET="$(pwd)"
WITH_DOCS=1 ; WITH_INFRA="" ; WITH_CI=1 ; DEPLOYABLE=0 ; PUBLIC=0
FORCE=0 ; SKIP_EXISTING=0 ; NO_LOCK=0 ; DRY_RUN=0 ; MINIMAL=0 ; NEO4J=0 ; TYPESCRIPT=0
UI_TOOL="none" ; TEST_QUEUE=0
CONDUCT_CONTACT="CONDUCT-CONTACT-NOT-SET"   # no default address: check_setup.py reports this marker
ASSURANCE="standard" ; ASSURANCE_SET=0
TIERS_FILE="${ASSURANCE_TIERS:-$SCRIPT_DIR/../../assurance-profile/assets/tiers.tsv}"
LIMITS_FILE="$SCRIPT_DIR/../../assurance-profile/assets/limits.tsv"
RUBRIC_FILE="$SCRIPT_DIR/../../assurance-profile/assets/setup-rubric.tsv"
STYLES_FILE="$SCRIPT_DIR/../../development-style/assets/styles.tsv"
STYLE_GATE_FILE="$SCRIPT_DIR/../../development-style/assets/gate.tsv"
STYLE="" ; STYLE_ARG="" ; STYLE_GIVEN=0 ; DECISION_ID=""
# OpenSpec version this skill pins schemas against (kept in sync with openspec/openspec-version.txt).
OPENSPEC_PIN="2.4.2"

usage() {
  cat <<'EOF'
Usage: scaffold.sh -p PACKAGE -n "PROJECT NAME" [options]

Required:
  -p, --package NAME     top-level Python package (e.g. myproject) — NO src/
  -n, --name "NAME"      human project title (e.g. "My Project")

Options:
  -s, --slug SLUG        repo/kebab slug          (default: derived from package)
  -a, --archetype TYPE   product|library|doc-only  (default: the recorded archetype, else product)
                         legacy aliases service|pipeline|cli -> product
      --deployable       this repo ships a deployable artifact -> CD TODO stub (ci-cd-delivery)
      --neo4j            project the PINNED gen-neo4j-constraints/gen-neomodel generators into
                          scripts/ (product + LinkML only — see references/spine-projection.md)
      --linkml-generators DIR  the linkml-engineering skill's scripts/linkml_neo4j/ folder
                         (default: $LINKML_NEO4J_DIR, else the sibling skill in a source checkout)
      --typescript       add typescript to .serena/project.yml language_servers (also set when
                         a frontend/ folder exists in the target)
      --ui-tool TOOL     playwright|cypress|none  (default: none; product only) record the UI tool:
                         its config, make target and the AGENTS.md line (rules: the ui-testing skill).
                         TypeScript with --typescript or a frontend/ folder, else Python (Playwright)
      --assurance TIER   script|standard|critical  (default: standard; product|library) which checks
                         block, report or are off (rules: the assurance-profile skill)
      --style NAME[:ID]  engineered|prototype-first|low-code, with a decision id (letters, digits,
                         hyphens) where needed (default: the recorded style, else engineered), written
                         once to skillery-conf.toml; gives the default --assurance tier
                         (rules: the development-style skill)
      --test-queue      add the test queue to a Python package (product|library); a doc-only
                         repository is refused (exit 2)
      --python VER       Python version           (default: 3.12)
      --org ORG          GitHub org               (default: meaningfy-ws)
      --conduct-contact ADDRESS  the project's mail address for conduct reports, for CODE_OF_CONDUCT.md
                         (no default: without it the file holds a marker that `make check-setup` reports)
      --branch BRANCH    default/PR branch        (default: develop)
      --desc "TEXT"      one-line description      (default: "")
      --target DIR       repo root to scaffold     (default: current directory)
      --minimal          MINIMAL mode: write ONLY the agentic files (AGENTS.md + CLAUDE.md pointer),
                         the .claude/ layout, and print the install commands. Nothing else.
      --no-docs          skip the Antora docs pillar
      --infra            add the Docker/infra pillar (default: only for a product)
      --no-infra         skip the Docker/infra pillar
      --no-ci            skip the GitHub Actions pillar
      --public           the GitHub repository is public: CI also gets the job `artefacts`
                         (product|library; default: private, see references/ci-and-infra.md)
      --no-lock          do not run `uv lock` after scaffolding
      --dry-run          report a gap analysis (+ create / = keep) and write NOTHING
      --force            overwrite existing files without asking
      --skip-existing    keep existing files, no prompt (non-interactive)
  -h, --help             show this help

Modes:
  greenfield   empty repo            scaffold.sh -p pkg -n "Name"
  minimal      agentic files only    scaffold.sh -p pkg -n "Name" --minimal
  gap report   existing repo, audit  scaffold.sh -p pkg -n "Name" --dry-run
  fill gaps    existing repo, apply  scaffold.sh -p pkg -n "Name" --skip-existing
For the full modernization (brownfield) workflow see references/modernizing-existing-projects.md.
For what the spine projection lays down see references/spine-projection.md.
After running, see SKILL.md "Before you hand over" for the Definition-of-Done.
EOF
}

# ---- arg parsing ----------------------------------------------------------
while [[ $# -gt 0 ]]; do
  case "$1" in
    -p|--package) PACKAGE="$2"; shift 2;;
    -n|--name)    PROJECT_NAME="$2"; shift 2;;
    -s|--slug)    SLUG="$2"; shift 2;;
    -a|--archetype) ARCHETYPE="$2"; ARCHETYPE_SET=1; shift 2;;
    --python)     PYVER="$2"; shift 2;;
    --org)        ORG="$2"; shift 2;;
    --conduct-contact)
                  [[ "${2:-}" =~ ^[^[:space:]@\<\>]+@[^[:space:]@\<\>]+\.[^[:space:]@\<\>]+$ ]] \
                    || { echo "ERROR: --conduct-contact needs a mail address (name@domain.tld)." >&2; exit 2; }
                  CONDUCT_CONTACT="<$2>"; shift 2;;
    --branch)     BRANCH="$2"; shift 2;;
    --desc)       DESC="$2"; shift 2;;
    --target)     TARGET="$2"; shift 2;;
    --deployable) DEPLOYABLE=1; shift;;
    --neo4j)      NEO4J=1; shift;;
    --typescript) TYPESCRIPT=1; shift;;
    --ui-tool)    UI_TOOL="$2"; shift 2;;
    --test-queue) TEST_QUEUE=1; shift;;
    --assurance)  ASSURANCE="$2"; ASSURANCE_SET=1; shift 2;;
    --style)      [[ $# -ge 2 ]] || { echo "ERROR: --style needs a value." >&2; exit 2; }
                  STYLE_ARG="$2"; STYLE_GIVEN=1; shift 2;;
    --linkml-generators) LINKML_NEO4J_DIR="$2"; shift 2;;
    --minimal)    MINIMAL=1; shift;;
    --no-docs)    WITH_DOCS=0; shift;;
    --infra)      WITH_INFRA=1; shift;;
    --no-infra)   WITH_INFRA=0; shift;;
    --no-ci)      WITH_CI=0; shift;;
    --public)     PUBLIC=1; shift;;
    --no-lock)    NO_LOCK=1; shift;;
    --dry-run)    DRY_RUN=1; shift;;
    --force)      FORCE=1; shift;;
    --skip-existing) SKIP_EXISTING=1; shift;;
    -h|--help)    usage; exit 0;;
    *) echo "unknown option: $1" >&2; usage; exit 2;;
  esac
done

[[ -z "$PACKAGE" || -z "$PROJECT_NAME" ]] && { echo "ERROR: --package and --name are required." >&2; usage; exit 2; }
[[ "$PACKAGE" =~ ^[a-z_][a-z0-9_]*$ ]] || { echo "ERROR: package must be a valid lowercase python identifier." >&2; exit 2; }
[[ -z "$SLUG" ]] && SLUG="$(echo "$PACKAGE" | tr '_' '-')"
PYVER_NODOT="${PYVER//./}"
# Serena language servers: python always; typescript when asked for or a frontend/ folder exists.
SERENA_EXTRA=""
if [[ "$TYPESCRIPT" -eq 1 || -d "$TARGET/frontend" ]]; then SERENA_EXTRA="- typescript"; fi

# UI tool (design D-6): the language is TypeScript under the same trigger as Serena, else Python.
# Cypress is always JavaScript. Fragments are inserted into the Makefile, pyproject and AGENTS.md.
case "$UI_TOOL" in
  none|playwright|cypress) ;;
  *) echo "ERROR: unknown --ui-tool '$UI_TOOL' (use playwright|cypress|none)." >&2; exit 2;;
esac
# Development style (development-styles D-3): the value reaches a TOML file, so both parts are
# matched whole against strict patterns before anything else reads them.
STYLE_NAME_RE='^[a-z]+(-[a-z]+)*$' ; DECISION_RE='^[A-Za-z0-9]+(-[A-Za-z0-9]+)*$'
if [[ "$STYLE_GIVEN" -eq 1 ]]; then
  STYLE="${STYLE_ARG%%:*}"
  [[ "$STYLE" =~ $STYLE_NAME_RE ]] || { echo "ERROR: unknown --style (use engineered|prototype-first|low-code)." >&2; exit 2; }
  if [[ "$STYLE_ARG" == *:* ]]; then
    DECISION_ID="${STYLE_ARG#*:}"
    [[ "$DECISION_ID" =~ $DECISION_RE ]] || { echo "ERROR: the --style decision id must be letters, digits and hyphens." >&2; exit 2; }
  fi
fi
# The settings (one-config-file D-7): skillery-conf.toml, or the two old files until they are moved. The
# reader's `show` answers for both and stops the run on a file it cannot read. STYLE_FILE and TIER_FILE
# are the files that exist and hold each part, empty for none. With either, the run writes no settings.
exists() { [[ -e "$1" || -L "$1" ]]; }
STYLE_FILE="" ; TIER_FILE="" ; MOVE_COMMAND=""
SET_STYLE="" ; SET_TIER="" ; SET_ARCHETYPE="" ; SET_DECIDED=0 ; SET_OVERRIDES=0
exists "$TARGET/development-style.toml" && STYLE_FILE="development-style.toml"
exists "$TARGET/quality-profile.toml" && TIER_FILE="quality-profile.toml"
if [[ -n "$STYLE_FILE$TIER_FILE" ]]; then
  reader="$TARGET/scripts/quality/skillery_conf.py" ; [[ -f "$reader" ]] || reader="$TPL/quality/skillery_conf.py"
  MOVE_COMMAND="$(printf 'python3 %q move %q' "$reader" "$TARGET")"
fi
exists "$TARGET/skillery-conf.toml" && { STYLE_FILE="skillery-conf.toml"; TIER_FILE="skillery-conf.toml"; }
if [[ -n "$STYLE_FILE$TIER_FILE" ]]; then
  shown="$(python3 -I "$TPL/quality/skillery_conf.py" show "$TARGET")" || exit 2
  while IFS='=' read -r key value; do
    case "$key" in
      style) SET_STYLE="$value";; tier) SET_TIER="$value";; archetype) SET_ARCHETYPE="$value";;
      decided) SET_DECIDED="$value";; overrides) SET_OVERRIDES="$value";;
    esac
  done <<<"$shown"
fi
case "$SET_TIER" in
  ""|script|standard|critical) ;;
  *) echo "ERROR: $TIER_FILE has no readable tier: expected the line tier = \"script|standard|critical\"." >&2; exit 2;;
esac
# The recorded archetype is the default of a re-run; a given flag wins over it.
ARCHETYPE_SOURCE=""
[[ "$ARCHETYPE_SET" -eq 0 && -n "$SET_ARCHETYPE" ]] && { ARCHETYPE="$SET_ARCHETYPE"; ARCHETYPE_SOURCE=" in $TIER_FILE"; }
# Archetypes: product | library | doc-only. Legacy aliases (service/pipeline/cli) collapse to product.
case "$ARCHETYPE" in
  service|pipeline|cli) ARCHETYPE="product";;
  product|library|doc-only|docs-only) ;;
  *) echo "ERROR: unknown archetype '$ARCHETYPE'$ARCHETYPE_SOURCE (use product|library|doc-only)." >&2; exit 2;;
esac
[[ "$ARCHETYPE" == "docs-only" ]] && ARCHETYPE="doc-only"   # tolerate the older spelling
# Derived flags: product gets code layers + architecture/model/; doc-only is non-code.
PRODUCT=0 ; CODE=1
[[ "$ARCHETYPE" == "product" ]] && PRODUCT=1
[[ "$ARCHETYPE" == "doc-only" ]] && CODE=0
WITH_INFRA="${WITH_INFRA:-$PRODUCT}"
# A doc-only repository has no quality profile: this Makefile line tells `make check-setup` what it is.
ARCHETYPE_LINE="" ; [[ "$CODE" -eq 0 ]] && ARCHETYPE_LINE="ARCHETYPE = doc-only"
[[ "$UI_TOOL" != "none" && "$ARCHETYPE" != "product" ]] && { echo "ERROR: --ui-tool needs the product archetype." >&2; exit 2; }
[[ "$TEST_QUEUE" -eq 1 && "$ARCHETYPE" == "doc-only" ]] && { echo "ERROR: --test-queue needs a Python package (not the doc-only archetype)." >&2; exit 2; }
# named_values LABEL : the values AGENTS.md names on such lines, matched as the checks match them.
named_values() {
  [[ -f "$TARGET/AGENTS.md" ]] || return 0
  LC_ALL=C sed -n -E "s/^[[:space:]]*-[[:space:]]*\*\*$1:\*\*[[:space:]]*\`?([[:alnum:]_-]+).*/\1/p" "$TARGET/AGENTS.md"
}
names() { grep -qxF -- "$2" <<<"$(named_values "$1")"; }   # names LABEL VALUE
other_named() { named_values "$1" | awk -v value="$2" '$0 != value && !found++'; }   # the first other one
# The recorded style: the settings', else engineered for a repository already set up.
HAS_REGISTRY=0 ; [[ -f "$TARGET/scripts/quality/assurance-tiers.tsv" ]] && HAS_REGISTRY=1
RECORDED="$SET_STYLE"
[[ -z "$RECORDED" && ( -n "$STYLE_FILE$TIER_FILE" || -d "$TARGET/openspec" || "$HAS_REGISTRY" -eq 1 ) ]] && RECORDED="engineered"
if [[ "$STYLE_GIVEN" -eq 1 && -n "$RECORDED" && "$STYLE" != "$RECORDED" ]]; then
  # With no settings file, a flag that agrees with AGENTS.md gives a lost value again (DD-13).
  if [[ -n "$STYLE_FILE$TIER_FILE" ]] || ! names "Development style" "$STYLE"; then
    echo "ERROR: the recorded style is $RECORDED but --style says $STYLE; a style changes only through the promotion gate (development-style)." >&2; exit 2
  fi
fi
STYLE="${STYLE:-${RECORDED:-engineered}}"
# The style's data lives in the sibling skill; a --minimal run with no style given or recorded needs none.
DEFAULT_TIER="standard"
if [[ "$MINIMAL" -eq 0 || "$STYLE_GIVEN" -eq 1 || -n "$STYLE_FILE$TIER_FILE" ]]; then
  for f in "$STYLES_FILE" "$STYLE_GATE_FILE"; do
    [[ -f "$f" ]] || { echo "MISSING: $f (the development-style skill; reinstall meaningfy-building)" >&2; exit 1; }
  done
  DEFAULT_TIER="$(awk -F'\t' -v style="$STYLE" '!/^#/ && $1 == style { print $3 }' "$STYLES_FILE")"
  [[ -n "$DEFAULT_TIER" ]] || { echo "ERROR: unknown style '$STYLE' (--style${STYLE_FILE:+ or $STYLE_FILE}; see $(basename "$STYLES_FILE"))." >&2; exit 2; }
  # The style's tier is a default: --assurance and, below, a written tier win over it.
  [[ "$ASSURANCE_SET" -eq 0 && "$ARCHETYPE" != "doc-only" && "$MINIMAL" -eq 0 ]] && ASSURANCE="$DEFAULT_TIER"
fi
# Assurance tier (design D-4): the default never triggers a refusal, only a given flag does.
case "$ASSURANCE" in
  script|standard|critical) ;;
  *) echo "ERROR: unknown --assurance '$ASSURANCE' (use script|standard|critical)." >&2; exit 2;;
esac
[[ "$ASSURANCE_SET" -eq 1 && ( "$ARCHETYPE" == "doc-only" || "$MINIMAL" -eq 1 ) ]] \
  && { echo "ERROR: --assurance does not apply to a doc-only repository or --minimal." >&2; exit 2; }
# A value that AGENTS.md names and no settings file records (one-config-file DD-13): the file, or its
# line, is lost or misnamed, and a run would write the default over the only sign of it. A given flag is
# not stopped, and the hint offers one only where the run then accepts it: with no settings file.
# way_out LINE FLAG : the way out other than git; a run completes no settings file that exists (DD-17).
# Older check scripts refuse the move, so the upgrade steps that copy the newer ones are named (DD-23).
MOVE_STEPS="${MOVE_COMMAND:+copy the newer scripts (project-setup, references/modernizing-existing-projects.md), run $MOVE_COMMAND}"
way_out() {
  if [[ -n "$STYLE_FILE$TIER_FILE" ]]; then echo ", or ${MOVE_STEPS:+$MOVE_STEPS and }add the line $1 at the top of skillery-conf.toml"
  elif [[ -n "$2" ]]; then echo ", or give $2"; fi
}
if [[ -z "$SET_STYLE" && "$STYLE_GIVEN" -eq 0 ]]; then
  named="$(other_named "Development style" "$STYLE")"
  hint="$(way_out "style = \"$named\"" --style)"
  [[ -z "$named" ]] || { echo "ERROR: AGENTS.md names the style $named but no settings file records it; restore it (git log -- development-style.toml skillery-conf.toml)$hint; nothing written." >&2; exit 2; }
fi
# Whatever the archetype (DD-19): a doc-only repository names no tier, so one that is named shows a loss.
if [[ -z "$SET_TIER" && "$ASSURANCE_SET" -eq 0 ]]; then
  named="$(other_named "Assurance tier" "$DEFAULT_TIER")"
  flag="--assurance" ; [[ "$MINIMAL" -eq 1 || "$ARCHETYPE" == "doc-only" ]] && flag=""   # refused with these
  hint="$(way_out "tier = \"$named\"" "$flag")"
  [[ -z "$named" ]] || { echo "ERROR: AGENTS.md names the tier $named but no settings file records it; restore it (git log -- quality-profile.toml skillery-conf.toml)$hint; nothing written." >&2; exit 2; }
fi
# The recorded tier: the settings', else the style's default where the registry shows that a tier
# applies. It is used when no flag is given; another tier is refused.
if [[ "$ARCHETYPE" != "doc-only" && "$MINIMAL" -eq 0 ]]; then
  recorded_tier="$SET_TIER"
  if [[ -z "$SET_TIER" && "$HAS_REGISTRY" -eq 1 ]] && ! names "Assurance tier" "$ASSURANCE"; then recorded_tier="$DEFAULT_TIER"; fi
  if [[ "$ASSURANCE_SET" -eq 1 && -n "$recorded_tier" && "$ASSURANCE" != "$recorded_tier" ]]; then
    source="the default of the style $STYLE" ; [[ -n "$SET_TIER" ]] && source="$TIER_FILE"
    echo "ERROR: the recorded tier is $recorded_tier ($source) but --assurance says $ASSURANCE; change the tier in the settings (assurance-profile) or drop the flag." >&2; exit 2
  fi
  ASSURANCE="${recorded_tier:-$ASSURANCE}"
  # An existing file is never written, so a line this run needs must be in it already.
  if [[ -n "$STYLE_FILE$TIER_FILE" ]]; then
    lacking=""
    [[ -z "$SET_TIER" && "$ASSURANCE" != "$DEFAULT_TIER" ]] && lacking="tier = \"$ASSURANCE\""
    [[ -z "$SET_ARCHETYPE" && "$ARCHETYPE" != "product" ]] && lacking="${lacking:+$lacking and }archetype = \"$ARCHETYPE\""
    advice="add it at the top of skillery-conf.toml" ; [[ -n "$MOVE_STEPS" ]] && advice="first $MOVE_STEPS, then $advice"
    [[ -z "$lacking" ]] || { echo "ERROR: ${TIER_FILE:-$STYLE_FILE} lacks a line this run needs: $lacking; $advice; nothing written." >&2; exit 2; }
  fi
  [[ "$SET_OVERRIDES" -eq 0 ]] \
    || echo "NOTE: $TIER_FILE has [[override]] tables: move their targets between CHECKS and ADVISORY in the Makefile by hand."
fi
# A lighter style on a critical tier needs a decision id (D-3). An existing record is never
# rewritten, so there the id is the one its last gate entry holds, not the flag's.
if [[ "$ASSURANCE" == "critical" && "$STYLE" != "engineered" ]]; then
  if [[ -n "$STYLE_FILE" ]]; then decided="$SET_DECIDED"
  else decided=0 ; [[ -n "$DECISION_ID" ]] && decided=1 ; fi
  [[ "$decided" -eq 1 ]] || { echo "ERROR: a critical repository takes the engineered style; $STYLE needs a decision id (--style $STYLE:<id>, or on the last gate entry of an existing settings file)." >&2; exit 2; }
fi
[[ -z "$MOVE_COMMAND" ]] || echo "NOTE: optional, in a pull request of its own: move the old settings files: $MOVE_COMMAND"
# The AGENTS.md style line (D-3): a lighter style only.
STYLE_LINE=""
[[ "$STYLE" != "engineered" ]] && STYLE_LINE="- **Development style:** $STYLE (skillery-conf.toml): load the **development-style** skill before you act."
[[ "$STYLE" == "prototype-first" ]] && STYLE_LINE="${STYLE_LINE%.}, and get the fate decision before you build anything."
SCRIPT=0 ; [[ "$ASSURANCE" == "script" && "$ARCHETYPE" != "doc-only" && "$MINIMAL" -eq 0 ]] && SCRIPT=1
[[ "$SCRIPT" -eq 1 ]] && WITH_CI=0   # Script writes no CI workflow (design D-5)
# The AGENTS.md tier line (design D-7): only where a tier applies.
ASSURANCE_LINE=""
[[ "$CODE" -eq 1 && "$MINIMAL" -eq 0 ]] && ASSURANCE_LINE="- **Assurance tier:** $ASSURANCE (\`skillery-conf.toml\`); levels and changes → **assurance-profile**"
if [[ "$ASSURANCE" == "script" ]]; then
  for pair in "--ui-tool:$([[ "$UI_TOOL" != none ]] && echo 1 || echo 0)" "--test-queue:$TEST_QUEUE" \
              "--neo4j:$NEO4J" "--deployable:$DEPLOYABLE"; do
    [[ "${pair##*:}" -eq 1 ]] && { echo "ERROR: ${pair%%:*} needs Standard or Critical (not --assurance script)." >&2; exit 2; }
  done
fi
# Test queue (--test-queue): the pins go into pyproject's test group and [tool.uv.sources]; test-control.mk is written below.
TQ_DEPS_FILE="" ; TQ_SOURCES_FILE=""
if [[ "$TEST_QUEUE" -eq 1 ]]; then TQ_DEPS_FILE="$TPL/test-queue/pyproject-deps.tmpl" ; TQ_SOURCES_FILE="$TPL/test-queue/pyproject-sources.tmpl"; fi
UI_LANG="" ; UI_NAME="" ; UI_DIR="." ; UI_TESTS_DIR="tests/e2e" ; UI_PY_DEPS_FILE="" ; UI_MAKE_FILE="" ; UI_RUFF_FILE="" ; UI_LINE=""
if [[ "$UI_TOOL" != "none" ]]; then
  # A config in frontend/ reaches the repository's tests/e2e one level up.
  [[ -d "$TARGET/frontend" ]] && { UI_DIR="frontend"; UI_TESTS_DIR="../tests/e2e"; }
  if [[ "$UI_TOOL" == "cypress" ]]; then
    UI_NAME="Cypress" ; UI_LANG="JavaScript" ; UI_MAKE_SRC="$TPL/ui/Makefile-cypress.tmpl"
  elif [[ -n "$SERENA_EXTRA" ]]; then
    UI_NAME="Playwright" ; UI_LANG="TypeScript" ; UI_MAKE_SRC="$TPL/ui/Makefile-playwright-node.tmpl"
  else
    UI_NAME="Playwright" ; UI_LANG="Python" ; UI_MAKE_SRC="$TPL/ui/Makefile-playwright-python.tmpl"
    UI_PY_DEPS_FILE="$TPL/ui/pyproject-playwright-deps.tmpl"
    UI_RUFF_FILE="$TPL/ui/ruff-e2e-ignore.tmpl"
  fi
  [[ -f "$UI_MAKE_SRC" ]] || { echo "  MISSING TEMPLATE: $UI_MAKE_SRC" >&2; exit 1; }
  UI_MAKE_FILE="$UI_MAKE_SRC"   # its <<UI_DIR>> is substituted by render's second pass
  UI_LINE="UI tests: $UI_NAME ($UI_LANG)"
fi

# Gate lists (design D-2): the registry's make rows at the tier's enforced and advisory level, in row
# order. One awk program validates each line against D-1 and prints the two lists (nothing is written
# before it passes). Minimal mode renders no Makefile and reads no registry. The SET_ lists are the same
# with the recorded overrides, as check_profile.py applies them: the warning about a Makefile names them.
CHECKS_LIST="" ; ADVISORY_LIST="" ; SET_CHECKS="" ; SET_ADVISORY="" ; OVERRIDES=""
if [[ "$MINIMAL" -eq 0 ]]; then
  [[ -f "$TIERS_FILE" ]] || { echo "MISSING: $TIERS_FILE (reinstall meaningfy-building)" >&2; exit 1; }
  if [[ "$SET_OVERRIDES" -gt 0 ]]; then
    OVERRIDES="$(python3 -I -B -c 'import sys; sys.path.insert(0, sys.argv[1]); import skillery_conf
for table in skillery_conf.read(sys.argv[2]).override: print(table.get("check"), table.get("level"))' \
      "$TPL/quality" "$TARGET")" || exit 2
  fi
  lists="$(OVERRIDES="$OVERRIDES" awk -F'\t' -v tier="$ASSURANCE" -v name="$(basename "$TIERS_FILE")" '
    function bad(field, why) { printf "%s:%d: %s: %s\n", name, NR, field, why > "/dev/stderr"; failed = 1; exit 1 }
    BEGIN { col = (tier == "script") ? 4 : (tier == "standard") ? 5 : 6
            rank["off"] = 1; rank["advisory"] = 2; rank["enforced"] = 3
            n = split(ENVIRON["OVERRIDES"], line, "\n")
            for (i = 1; i <= n; i++) if (split(line[i], pair, " ") == 2 && pair[2] in rank) set[pair[1]] = pair[2] }
    /^#/ || /^[[:space:]]*$/ { next }
    { if (NF != 7) bad("fields", "expected 7, got " NF)
      if ($1 !~ /^[a-z][a-z0-9]*(-[a-z0-9]+)*$/) bad("id", "not kebab-case")
      if ($1 in seen) bad("id", "duplicate")
      seen[$1] = 1
      if ($2 !~ /^(make|tester|method)$/) bad("by", "not make, tester or method")
      if (($2 == "make") != ($3 != "-")) bad("target", "a make target exactly when by is make")
      for (c = 4; c <= 6; c++) if (!($c in rank)) bad("level", "not off, advisory or enforced")
      if (rank[$4] > rank[$5] || rank[$5] > rank[$6]) bad("levels", "fall from script to standard to critical")
      if ($7 ~ /^[[:space:]]*$/) bad("concept", "empty")
      if ($2 == "make" && $col == "enforced") { ec = ec sep1 $3; sep1 = " " }
      if ($2 == "make" && $col == "advisory") { ac = ac sep2 $3; sep2 = " " }
      level = ($1 in set) ? set[$1] : $col
      if ($2 == "make" && level == "enforced") { es = es sep3 $3; sep3 = " " }
      if ($2 == "make" && level == "advisory") { as = as sep4 $3; sep4 = " " } }
    END { if (failed) exit 1; print ec; print ac; print es; print as }' "$TIERS_FILE")" || exit 1
  # A doc-only repository has no tier and no code: only the checks whose files it gets.
  [[ "$CODE" -eq 0 ]] && lists=$'check-bindings validate-spine check-specs\n\ncheck-bindings validate-spine check-specs\n'
  CHECKS_LIST="$(sed -n 1p <<<"$lists")" ; ADVISORY_LIST="$(sed -n 2p <<<"$lists")"
  SET_CHECKS="$(sed -n 3p <<<"$lists")" ; SET_ADVISORY="$(sed -n 4p <<<"$lists")"
fi

[[ "$DRY_RUN" -eq 1 ]] && echo "DRY RUN — gap analysis only, no files written." || true
echo "Scaffolding '$PROJECT_NAME' (package: $PACKAGE, slug: $SLUG, archetype: $ARCHETYPE) into: $TARGET"
echo "  pillars: docs=$WITH_DOCS infra=$WITH_INFRA ci=$WITH_CI  python=$PYVER branch=$BRANCH"
echo "  legend: '+ create' = missing (gap)   '= keep' = already present"
[[ "$DRY_RUN" -eq 1 && "$MINIMAL" -eq 0 ]] && printf '  assurance: %s\n  CHECKS = %s\n  ADVISORY = %s\n' "$ASSURANCE" "$CHECKS_LIST" "$ADVISORY_LIST"

# ---- helpers --------------------------------------------------------------
# esc VALUE : escape a string for safe use as a sed s/// replacement (| delimiter).
esc() { printf '%s' "$1" | sed -e 's/[&|\\]/\\&/g'; }

# render SRC DEST : substitute placeholders from SRC, write to DEST (no-clobber aware).
render() {
  local src="$1" dst="$2"
  [[ -f "$src" ]] || { echo "  MISSING TEMPLATE: $src" >&2; exit 1; }
  if [[ "$DRY_RUN" -eq 1 ]]; then
    [[ -e "$dst" ]] && echo "  = keep   ${dst#"$TARGET"/}" || echo "  + create ${dst#"$TARGET"/}"
    return 0
  fi
  mkdir -p "$(dirname "$dst")"
  if [[ -e "$dst" ]]; then
    if [[ "$FORCE" -eq 1 ]]; then :
    elif [[ "$SKIP_EXISTING" -eq 1 ]]; then echo "  skip (exists): ${dst#"$TARGET"/}"; return 0
    else
      if [[ ! -t 0 ]]; then
        echo "  ${dst#"$TARGET"/} exists and there is no terminal to ask: re-run with --skip-existing or --force" >&2
        exit 1
      fi
      read -r -p "  overwrite ${dst#"$TARGET"/}? [y/N] " a
      [[ "${a:-N}" =~ ^[Yy]$ ]] || { echo "  kept existing"; return 0; }
    fi
  fi
  # The UI placeholders sit alone on a line: replaced by a fragment or a line, else the line goes.
  # The first pass inserts the fragments; the second pass substitutes every placeholder, theirs too.
  local ui_sed=() m f
  for m in UI_PY_DEPS UI_MAKE_TARGETS UI_RUFF_IGNORE TEST_QUEUE_DEPS TEST_QUEUE_SOURCES; do
    case "$m" in UI_PY_DEPS) f="$UI_PY_DEPS_FILE";; UI_MAKE_TARGETS) f="$UI_MAKE_FILE";; UI_RUFF_IGNORE) f="$UI_RUFF_FILE";;
      TEST_QUEUE_DEPS) f="$TQ_DEPS_FILE";; *) f="$TQ_SOURCES_FILE";; esac
    if [[ -n "$f" ]]; then ui_sed+=(-e "/^<<$m>>\$/{" -e "r $f" -e "d" -e "}"); else ui_sed+=(-e "/^<<$m>>\$/d"); fi
  done
  # The tier line shows only where a tier applies; Script drops the spine and layering ranges.
  if [[ -n "$ASSURANCE_LINE" ]]; then ui_sed+=(-e "s|^<<ASSURANCE_LINE>>\$|$(esc "$ASSURANCE_LINE")|")
  else ui_sed+=(-e "/^<<ASSURANCE_LINE>>\$/d"); fi
  if [[ -n "$ARCHETYPE_LINE" ]]; then ui_sed+=(-e "s|^<<ARCHETYPE_LINE>>\$|$ARCHETYPE_LINE|")
  else ui_sed+=(-e "/^<<ARCHETYPE_LINE>>\$/d"); fi
  if [[ -n "$STYLE_LINE" ]]; then ui_sed+=(-e "s|^<<STYLE_LINE>>\$|$(esc "$STYLE_LINE")|")
  else ui_sed+=(-e "/^<<STYLE_LINE>>\$/d"); fi
  if [[ "$SCRIPT" -eq 1 ]]; then ui_sed+=(-e "/^<<NOT_SCRIPT>>\$/,/^<<\\/NOT_SCRIPT>>\$/d")
  else ui_sed+=(-e "/^<<\\/\\{0,1\\}NOT_SCRIPT>>\$/d"); fi
  # The ranges of a public repository's CI; a private one's holds no heavy job (references/ci-and-infra.md).
  if [[ "$PUBLIC" -eq 1 ]]; then ui_sed+=(-e "/^# <<\\/\\{0,1\\}PUBLIC>>\$/d")
  else ui_sed+=(-e "/^# <<PUBLIC>>\$/,/^# <<\\/PUBLIC>>\$/d"); fi
  if [[ -n "$UI_LINE" ]]; then ui_sed+=(-e "s|^<<UI_TESTS_LINE>>\$|- $(esc "$UI_LINE")|")
  else ui_sed+=(-e "/^<<UI_TESTS_LINE>>\$/d"); fi
  if ! sed "${ui_sed[@]}" "$src" | sed \
           -e "s|<<UI_TESTS_DIR>>|$(esc "$UI_TESTS_DIR")|g" \
           -e "s|<<UI_DIR>>|$(esc "$UI_DIR")|g" \
           -e "s|<<PACKAGE>>|$(esc "$PACKAGE")|g" \
           -e "s|<<PROJECT_NAME>>|$(esc "$PROJECT_NAME")|g" \
           -e "s|<<PROJECT_SLUG>>|$(esc "$SLUG")|g" \
           -e "s|<<PYTHON_VERSION_NODOT>>|$(esc "$PYVER_NODOT")|g" \
           -e "s|<<PYTHON_VERSION>>|$(esc "$PYVER")|g" \
           -e "s|<<GITHUB_ORG>>|$(esc "$ORG")|g" \
           -e "s|<<CONDUCT_CONTACT>>|$(esc "$CONDUCT_CONTACT")|g" \
           -e "s|<<DEFAULT_BRANCH>>|$(esc "$BRANCH")|g" \
           -e "s|<<DESCRIPTION>>|$(esc "$DESC")|g" \
           -e "s|<<YEAR>>|$(esc "$YEAR")|g" \
           -e "s|<<SERENA_EXTRA_SERVERS>>|$(esc "$SERENA_EXTRA")|g" \
           -e "s|<<CHECKS>>|$(esc "$CHECKS_LIST")|g" \
           -e "s|<<ADVISORY>>|$(esc "$ADVISORY_LIST")|g" \
           > "$dst.tmp"; then
    echo "  RENDER FAILED: $src" >&2; rm -f "$dst.tmp"; exit 1
  fi
  mv "$dst.tmp" "$dst"
  echo "  wrote ${dst#"$TARGET"/}"
}

# write_settings : the first settings file, only for what differs from the defaults (one-config-file D-2).
# An existing one, of either generation, is never overwritten or completed, --force included.
write_settings() {
  if [[ -n "$STYLE_FILE$TIER_FILE" ]]; then
    [[ -z "$STYLE_FILE" ]] || echo "  = keep   $STYLE_FILE"
    [[ -z "$TIER_FILE" || "$TIER_FILE" == "$STYLE_FILE" ]] || echo "  = keep   $TIER_FILE"
    return 0
  fi
  # A doc-only or --minimal repository has no tier and no archetype to record.
  local tier="$DEFAULT_TIER" archetype="product"
  [[ "$CODE" -eq 1 && "$MINIMAL" -eq 0 ]] && { tier="$ASSURANCE"; archetype="$ARCHETYPE"; }
  [[ "$STYLE" == "engineered" && "$tier" == "$DEFAULT_TIER" && "$archetype" == "product" && -z "$DECISION_ID" ]] && return 0
  if [[ "$DRY_RUN" -eq 1 ]]; then echo "  + create skillery-conf.toml"; return 0; fi
  mkdir -p "$TARGET"
  python3 -I "$TPL/quality/skillery_conf.py" init "$TARGET" --style "$STYLE" --tier "$tier" --archetype "$archetype" \
    --date "$(date +%Y-%m-%d)" ${DECISION_ID:+--decision "$DECISION_ID"} --styles "$STYLES_FILE" >/dev/null || exit 2
  echo "  wrote skillery-conf.toml"
}

pyinit() { # create a package dir with an __init__.py if absent
  local dir="$1" body="${2:-}"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    [[ -f "$TARGET/$dir/__init__.py" ]] && echo "  = keep   $dir/__init__.py" || echo "  + create $dir/__init__.py"
    return 0
  fi
  mkdir -p "$TARGET/$dir"
  [[ -f "$TARGET/$dir/__init__.py" ]] || printf '%s' "$body" > "$TARGET/$dir/__init__.py"
}

# keepdir REL [NOTE] : ensure an (otherwise empty) directory exists, with a .gitkeep so it commits.
keepdir() {
  local rel="$1" note="${2:-}"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    [[ -d "$TARGET/$rel" ]] && echo "  = keep   $rel/" || echo "  + create $rel/"
    return 0
  fi
  mkdir -p "$TARGET/$rel"
  [[ -e "$TARGET/$rel/.gitkeep" ]] || printf '%s' "$note" > "$TARGET/$rel/.gitkeep"
}

# attribution_off : true when the Claude Code settings file switches AI attribution off; false also
# when it cannot be read.
attribution_off() {
  python3 -I -c '
import json, sys
found = json.load(open(sys.argv[1], encoding="utf-8"))["attribution"]
off = {"commit": "", "pr": "", "sessionUrl": False}
sys.exit(0 if found is False or all(found[key] == value for key, value in off.items()) else 1)
' "$1" 2>/dev/null
}

# scaffold_agentic : the agentic layer. AGENTS.md is the canonical, CLI-agnostic instruction file;
# CLAUDE.md is a thin pointer that imports it (@AGENTS.md). Both are REGULAR files — never a
# symlink. An existing symlink in either name is reported for reconciliation, never replaced.
# The .claude/ memory is a regenerable INDEX — the truth is architecture/use-cases/, and openspec/specs/
# for a spec no use-cases.csv row names (so we DO NOT render the retired EPIC/PLAN/task forms here).
# .claude/settings.json switches AI attribution off; an existing file that leaves it on is reported.
scaffold_agentic() {
  local f
  for f in AGENTS.md CLAUDE.md; do
    if [[ -L "$TARGET/$f" ]]; then
      if [[ "$DRY_RUN" -eq 1 ]]; then echo "  ! $f is a symlink — would need reconciling (references/agentic-setup.md)"
      else echo "  WARNING: $f is a symlink — leaving it; reconcile by hand (see references/agentic-setup.md)"; fi
    else
      render "$TPL/agentic/$f.tmpl" "$TARGET/$f"
    fi
  done
  [[ "$SCRIPT" -eq 1 ]] || render "$TPL/agentic/MEMORY.md.tmpl"  "$TARGET/.claude/memory/MEMORY.md"
  local settings=".claude/settings.json"
  # Never overwritten, not even with --force: it may hold the team's permissions and hooks.
  if [[ -e "$TARGET/$settings" || -L "$TARGET/$settings" ]]; then echo "  = keep   $settings"
  else render "$TPL/agentic/settings.json" "$TARGET/$settings"; fi
  if [[ -e "$TARGET/$settings" ]] && ! attribution_off "$TARGET/$settings"; then
    echo "  ! $settings does not switch AI attribution off — add the \"attribution\" block by hand (references/agentic-setup.md)"
  fi
  keepdir ".claude/skills"  "Project-specific skills only — do NOT vendor the skillery here."
  keepdir ".claude/agents"  "Optional thin local agent wrappers — usually rely on installed skillery agents."
}

# scaffold_openspec : project the spine (openspec/) — config, the PINNED meaningfy schema,
# durable specs/, and changes/ (+ archive/, with the inputs/ seed convention).
scaffold_openspec() {
  render "$TPL/openspec/config.yaml.tmpl"      "$TARGET/openspec/config.yaml"
  render "$TPL/openspec/specs-README.md.tmpl"  "$TARGET/openspec/specs/README.md"
  render "$TPL/openspec/changes-README.md.tmpl" "$TARGET/openspec/changes/README.md"
  keepdir "openspec/changes/archive" "Archived (completed) changes land here after /openspec-archive-change."
  # The use cases are the source of openspec/specs/ (make specs-project), so both exist together.
  render "$TPL/quality/project_specs.py"        "$TARGET/scripts/quality/project_specs.py"
  render "$TPL/quality/flip_records.py"         "$TARGET/scripts/quality/flip_records.py"
  keepdir "architecture/use-cases" "One folder per White use case: <name>/spec.md. Then make specs-project."
  # Copy the meaningfy schema PINNED from this skill's assets (skillery's openspec/schemas/meaningfy
  # links here; the pin is OPENSPEC_PIN, kept in sync with skillery's openspec/openspec-version.txt).
  local schema_src="$SCRIPT_DIR/../assets/openspec-schema/meaningfy"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    [[ -d "$TARGET/openspec/schemas/meaningfy" ]] \
      && echo "  = keep   openspec/schemas/meaningfy/ (pinned @ $OPENSPEC_PIN)" \
      || echo "  + create openspec/schemas/meaningfy/ (pinned @ $OPENSPEC_PIN, copied from the skill)"
  elif [[ -d "$schema_src" ]]; then
    local schema_dst="$TARGET/openspec/schemas/meaningfy"
    if [[ -d "$schema_dst" && "$FORCE" -ne 1 ]]; then
      # Never clobber in place and never nest meaningfy/meaningfy/. Default and
      # --skip-existing both leave an existing pinned schema untouched.
      echo "  skip (exists): openspec/schemas/meaningfy/ (re-run with --force to refresh; never clobbered in place)"
    else
      [[ -d "$schema_dst" ]] && rm -rf "$schema_dst"   # --force: clean replace, not copy-into-dir
      mkdir -p "$TARGET/openspec/schemas"
      cp -R "$schema_src" "$schema_dst"
      echo "  copied openspec/schemas/meaningfy/ (PINNED @ $OPENSPEC_PIN — refresh via --force; see references/spine-projection.md)"
    fi
  else
    echo "  NOTE: meaningfy schema not found in the skill ($schema_src) — reinstall project-setup."
  fi
}

# scaffold_neo4j_generators : project the PINNED gen-neo4j-constraints/gen-neomodel
# generators, shipped by the linkml-engineering skill in its scripts/linkml_neo4j/, into scripts/.
# An installed skill lives in its own plugin folder, so the caller passes that folder
# (--linkml-generators or LINKML_NEO4J_DIR); a source checkout finds the sibling skill. Only
# meaningful for a product using LinkML with a Neo4j target (--neo4j); see
# references/spine-projection.md.
scaffold_neo4j_generators() {
  local gen_src="${LINKML_NEO4J_DIR:-$SCRIPT_DIR/../../linkml-engineering/scripts/linkml_neo4j}"
  local gen_dst="$TARGET/scripts"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    [[ -d "$gen_dst" && -f "$gen_dst/gen_neo4j_constraints.py" ]] \
      && echo "  = keep   scripts/gen_neo4j_constraints.py, scripts/gen_neomodel.py (pinned)" \
      || echo "  + create scripts/gen_neo4j_constraints.py, scripts/gen_neomodel.py (pinned, copied from skillery)"
  elif [[ -d "$gen_src" ]]; then
    mkdir -p "$gen_dst"
    for f in gen_neo4j_constraints.py gen_neomodel.py; do
      if [[ -f "$gen_dst/$f" && "$FORCE" -ne 1 ]]; then
        echo "  skip (exists): scripts/$f (re-run with --force to refresh; never clobbered in place)"
      else
        cp "$gen_src/$f" "$gen_dst/$f"
        echo "  copied scripts/$f (PINNED — refresh via --force; see references/spine-projection.md)"
      fi
    done
  else
    echo "  NOTE: linkml-engineering generators not found ($gen_src) — pass --linkml-generators <the linkml-engineering skill's scripts/linkml_neo4j/>."
  fi
}

# The settings come first: a run that cannot write them writes nothing.
write_settings

# ---- minimal mode: agentic files + .claude/ layout only -------------------
if [[ "$MINIMAL" -eq 1 ]]; then
  echo "MINIMAL mode — agentic files (AGENTS.md + CLAUDE.md pointer) + .claude/ layout only."
  scaffold_agentic
  cat <<EOF

Minimal scaffold complete. Install the spine + skillery so AGENTS.md's routing resolves:
  npx -y @fission-ai/openspec@$OPENSPEC_PIN init --tools claude --profile core
  /plugin marketplace add meaningfy-ws/skillery#releases
  /plugin install meaningfy-core@meaningfy-skillery
  /plugin install meaningfy-building@meaningfy-skillery
  /plugin marketplace add DietrichGebert/ponytail && /plugin install ponytail@ponytail
For the full repo scaffold (package, tooling, openspec/, docs, CI) re-run without --minimal.
EOF
  exit 0
fi

# ---- 1. root config files -------------------------------------------------
render "$TPL/root/pyproject.toml.tmpl"            "$TARGET/pyproject.toml"
render "$TPL/root/ruff.toml.tmpl"                 "$TARGET/ruff.toml"
render "$TPL/root/mypy.ini.tmpl"                  "$TARGET/mypy.ini"
render "$TPL/root/pytest.ini"                     "$TARGET/pytest.ini"
render "$TPL/root/dot-coveragerc"                 "$TARGET/.coveragerc"
render "$TPL/root/dot-pre-commit-config.yaml"     "$TARGET/.pre-commit-config.yaml"
render "$TPL/root/dot-gitignore"                  "$TARGET/.gitignore"
render "$TPL/root/dot-semgrepignore"              "$TARGET/.semgrepignore"
render "$TPL/root/dot-serena-project.yml.tmpl"    "$TARGET/.serena/project.yml"
[[ "$SCRIPT" -eq 1 ]] || render "$TPL/root/dot-importlinter.tmpl" "$TARGET/.importlinter"
MAKEFILE_KEPT=0 ; [[ -f "$TARGET/Makefile" && "$FORCE" -ne 1 ]] && MAKEFILE_KEPT=1
render "$TPL/root/Makefile.tmpl"                  "$TARGET/Makefile"
# The settings' reader and the style check (D-1, D-5): every archetype and tier.
render "$TPL/quality/check_style.py"              "$TARGET/scripts/quality/check_style.py"
render "$TPL/quality/skillery_conf.py"            "$TARGET/scripts/quality/skillery_conf.py"
render "$STYLES_FILE"                             "$TARGET/scripts/quality/development-styles.tsv"
render "$STYLE_GATE_FILE"                         "$TARGET/scripts/quality/style-gate.tsv"
render "$TPL/quality/check_setup.py"              "$TARGET/scripts/quality/check_setup.py"
# A copy of the registry and the profile check (design D-5): product and library only.
if [[ "$CODE" -eq 1 ]]; then
  render "$TIERS_FILE"                            "$TARGET/scripts/quality/assurance-tiers.tsv"
  render "$LIMITS_FILE"                           "$TARGET/scripts/quality/assurance-limits.tsv"
  render "$TPL/quality/check_profile.py"          "$TARGET/scripts/quality/check_profile.py"
  render "$RUBRIC_FILE"                           "$TARGET/scripts/quality/setup-rubric.tsv"
fi
[[ "$TEST_QUEUE" -eq 1 ]] && render "$TPL/test-queue/test-control.mk" "$TARGET/test-control.mk"
[[ "$TEST_QUEUE" -eq 1 ]] && render "$TPL/test-queue/test_lanes.py" "$TARGET/tests/unit/test_lanes.py"
render "$TPL/root/sonar-project.properties.tmpl"  "$TARGET/sonar-project.properties"
render "$TPL/root/VERSION"                         "$TARGET/VERSION"
render "$TPL/root/LICENSE"                         "$TARGET/LICENSE"

# ---- 2. project docs ------------------------------------------------------
render "$TPL/project/README.md.tmpl"          "$TARGET/README.md"
render "$TPL/project/INSTALL.md.tmpl"         "$TARGET/INSTALL.md"
render "$TPL/project/CONTRIBUTING.md.tmpl"    "$TARGET/CONTRIBUTING.md"
render "$TPL/project/CODE_OF_CONDUCT.md.tmpl" "$TARGET/CODE_OF_CONDUCT.md"
if grep -qs 'CONDUCT-CONTACT-NOT-SET' "$TARGET/CODE_OF_CONDUCT.md"; then
  echo "  NOTE: CODE_OF_CONDUCT.md has no address for conduct reports: put the project's in place of CONDUCT-CONTACT-NOT-SET (--conduct-contact sets it in a new file)."
fi
render "$TPL/project/CHANGELOG.md.tmpl"       "$TARGET/CHANGELOG.md"
# SECURITY.md (coordinated disclosure) for code archetypes — content owned by meaningfy-release.
[[ "$CODE" -eq 1 ]] && render "$TPL/root/SECURITY.md.tmpl" "$TARGET/SECURITY.md"
# Shared-check scripts and tool checksums (D-1): code archetypes only; `make quality-tools` reads them.
[[ "$CODE" -eq 1 ]] && render "$TPL/quality/tools.sha256"        "$TARGET/scripts/quality/tools.sha256"
[[ "$CODE" -eq 1 ]] && render "$TPL/quality/semgrep.lock"        "$TARGET/scripts/quality/semgrep.lock"
[[ "$CODE" -eq 1 ]] && render "$TPL/quality/external_sources.py" "$TARGET/scripts/quality/external_sources.py"
[[ "$CODE" -eq 1 ]] && render "$TPL/quality/check_contracts.py"  "$TARGET/scripts/quality/check_contracts.py"
[[ "$CODE" -eq 1 ]] && render "$TPL/quality/derive_importlinter.py" "$TARGET/scripts/quality/derive_importlinter.py"
[[ "$CODE" -eq 1 ]] && render "$TPL/quality/check_port_contracts.py" "$TARGET/scripts/quality/check_port_contracts.py"
[[ "$CODE" -eq 1 ]] && render "$TPL/quality/check_test_integrity.py" "$TARGET/scripts/quality/check_test_integrity.py"
[[ "$CODE" -eq 1 ]] && render "$TPL/quality/check_fit.py"         "$TARGET/scripts/quality/check_fit.py"
[[ "$CODE" -eq 1 ]] && render "$TPL/quality/check_records.py"    "$TARGET/scripts/quality/check_records.py"
[[ "$CODE" -eq 1 ]] && render "$TPL/quality/render_records.py"   "$TARGET/scripts/quality/render_records.py"
[[ "$CODE" -eq 1 ]] && render "$TPL/quality/check_page.py"       "$TARGET/scripts/quality/check_page.py"
[[ "$CODE" -eq 1 ]] && render "$TPL/quality/artefact_checks.py"  "$TARGET/scripts/quality/artefact_checks.py"
# The record queries (D-10): run on `make records-rdf` output.
if [[ "$CODE" -eq 1 ]]; then
  for q in "$TPL"/quality/records-*.rq; do render "$q" "$TARGET/scripts/quality/${q##*/}"; done
fi

# The architecture source folder (design D-6): every tier, except Script without docs.
if [[ "$SCRIPT" -eq 0 || "$WITH_DOCS" -eq 1 ]]; then
  while IFS= read -r f; do
    rel="${f#"$TPL"/architecture/}"; render "$f" "$TARGET/architecture/$rel"
  done < <(find "$TPL/architecture" -type f)
fi

# ---- 3. top-level package skeleton (NO src/) ------------------------------
# doc-only repos carry no Python package, no tests, no model.
if [[ "$CODE" -eq 1 ]]; then
pyinit "$PACKAGE" "\"\"\"$PROJECT_NAME.\"\"\"

__version__ = \"0.1.0\"
"
# Layers depend on archetype: a library has no entrypoints; a product has the full four.
LAYERS="domain adapters services"
[[ "$ARCHETYPE" != "library" ]] && LAYERS="$LAYERS entrypoints"
if [[ "$SCRIPT" -eq 0 ]]; then
for layer in $LAYERS; do pyinit "$PACKAGE/$layer"; done
for layer in domain adapters services; do pyinit "$PACKAGE/commons/$layer"; done
pyinit "$PACKAGE/commons"
fi

# Conditional architecture/model/ (R5): the PRODUCT archetype scaffolds a LinkML model dir + the
# generate-models bridge. The model SOURCE and `make generate-models` are owned by the
# conceptual-modelling skill — project-setup only lays down the home and a seed schema.
if [[ "$PRODUCT" -eq 1 && "$SCRIPT" -eq 0 ]]; then
  keepdir "architecture/model" "LinkML conceptual model lives here. \`make generate-models\` renders targets (Pydantic, JSON Schema, OWL, SHACL). Owned by the conceptual-modelling skill."
  schema_seed="$TARGET/architecture/model/schema.yaml"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    [[ -e "$schema_seed" ]] && echo "  = keep   architecture/model/schema.yaml" || echo "  + create architecture/model/schema.yaml (LinkML seed)"
  elif [[ -e "$schema_seed" && "$FORCE" -ne 1 ]]; then
    [[ "$SKIP_EXISTING" -eq 1 ]] && echo "  skip (exists): architecture/model/schema.yaml" || echo "  kept existing architecture/model/schema.yaml"
  else
    cat > "$schema_seed" <<EOF
# LinkML conceptual model for $PROJECT_NAME (the living, representation-agnostic domain source).
# Edit the model HERE; never hand-edit generated targets. \`make generate-models\` renders
# Pydantic / JSON Schema / OWL / SHACL deterministically (outside the LLM path).
# Source choice (LinkML default vs model2owl) is an explicit decision — see the
# conceptual-modelling skill. Replace this seed with the real domain model.
id: https://w3id.org/$ORG/$SLUG
name: $SLUG
description: Conceptual model for $PROJECT_NAME.
prefixes:
  linkml: https://w3id.org/linkml/
default_range: string
imports:
  - linkml:types
classes:
  Thing:
    description: Replace with the first real domain entity.
EOF
    echo "  wrote architecture/model/schema.yaml (LinkML seed — see conceptual-modelling)"
  fi
fi

# Runnable products get a console entry point so `python -m <pkg>` works on day one.
if [[ "$ARCHETYPE" == "product" ]]; then
  main="$TARGET/$PACKAGE/__main__.py"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    [[ -e "$main" ]] && echo "  = keep   $PACKAGE/__main__.py" || echo "  + create $PACKAGE/__main__.py"
  else
  [[ -e "$main" && "$FORCE" -ne 1 ]] || cat > "$main" <<EOF
"""Console entry point for $PROJECT_NAME — \`python -m $PACKAGE\`."""


def main() -> None:  # pragma: no cover - stub; drop the pragma when you replace it
    """Replace this stub with the real entry point.

    service  -> start the web app (e.g. uvicorn) from entrypoints/
    cli      -> dispatch to entrypoints/cli.py
    pipeline -> trigger/serve the orchestrator
    """
    print("$PROJECT_NAME — replace this entry point (see $PACKAGE/entrypoints/).")


if __name__ == "__main__":  # pragma: no cover
    main()
EOF
  echo "  wrote $PACKAGE/__main__.py"
  fi
fi
fi  # CODE

# ---- 4. tests -------------------------------------------------------------
if [[ "$CODE" -eq 1 ]]; then
render "$TPL/tests/conftest.py"             "$TARGET/tests/conftest.py"
render "$TPL/tests/changed.py"              "$TARGET/tests/changed.py"
render "$TPL/tests/mutate_changed.py"       "$TARGET/tests/mutate_changed.py"
if [[ "$SCRIPT" -eq 1 ]]; then
  render "$TPL/tests/unit/test_smoke.py"    "$TARGET/tests/test_smoke.py"
  pyinit "tests"
  [[ "$DRY_RUN" -eq 0 ]] && mkdir -p "$TARGET/tests/test_data"
else
render "$TPL/tests/unit/test_smoke.py"      "$TARGET/tests/unit/test_smoke.py"
render "$TPL/tests/feature/example.feature" "$TARGET/tests/feature/example.feature"
render "$TPL/tests/feature/test_example.py" "$TARGET/tests/feature/test_example.py"
pyinit "tests"; pyinit "tests/unit"; pyinit "tests/feature"
pyinit "tests/e2e"; pyinit "tests/integration"
[[ "$DRY_RUN" -eq 0 ]] && mkdir -p "$TARGET/tests/test_data" "$TARGET/tests/manual"
[[ "$DRY_RUN" -eq 0 ]] && : > "$TARGET/tests/manual/.gitkeep"
fi
fi

# ---- 4b. UI tool (--ui-tool): config files; the Makefile, pyproject and AGENTS.md lines render above/below
if [[ "$UI_TOOL" != "none" ]]; then
  echo "  UI tool: $UI_NAME, language detected: $UI_LANG$([[ "$UI_LANG" != "Python" && "$UI_DIR" == "frontend" ]] && echo ' (frontend/ found: files go there)' || true)"
  if [[ "$UI_LANG" == "Python" ]]; then
    render "$TPL/ui/e2e-conftest.py.tmpl" "$TARGET/tests/e2e/conftest.py"
  else
    if [[ "$UI_TOOL" == "cypress" ]]; then
      render "$TPL/ui/cypress.config.js.tmpl" "$TARGET/$UI_DIR/cypress.config.js"
      render "$TPL/ui/cypress-preprocessorrc.json.tmpl" "$TARGET/$UI_DIR/.cypress-cucumber-preprocessorrc.json"
      render "$TPL/ui/cypress-support-e2e.js.tmpl" "$TARGET/tests/e2e/support/e2e.js"
    else
      render "$TPL/ui/playwright.config.ts.tmpl" "$TARGET/$UI_DIR/playwright.config.ts"
    fi
    # An existing package.json is never touched: name the dependencies to add instead.
    ui_pkg_src="$TPL/ui/package-$UI_TOOL.json.tmpl"
    if [[ -e "$TARGET/$UI_DIR/package.json" ]]; then
      deps="$(sed -n 's/^    "\([^"]*\)": "\([^"]*\)",\{0,1\}$/\1@\2/p' "$ui_pkg_src" | paste -sd' ' -)"
      echo "  WARNING: $UI_DIR/package.json exists: left untouched. Add these devDependencies: $deps"
    else
      render "$ui_pkg_src" "$TARGET/$UI_DIR/package.json"
    fi
  fi
fi

# ---- 5. agentic layer (AGENTS.md canonical) + spine (openspec/) ---------------
scaffold_agentic
if [[ "$SCRIPT" -eq 1 ]]; then
  echo "NOTE: Script tier skeleton: no openspec/, .importlinter, layer or commons folders, architecture/model/, tests/unit|feature|e2e|integration|manual, MEMORY.md or CI workflow; one tests/test_smoke.py. Re-run with --assurance standard for the full skeleton."
else
  scaffold_openspec
fi

# A kept Makefile, pyproject.toml or AGENTS.md misses the UI tool's part: name what to add.
if [[ "$UI_TOOL" != "none" && "$DRY_RUN" -eq 0 ]]; then
  ui_missing() { # FILE MARKER WHAT : warn when FILE lacks MARKER
    [[ -f "$TARGET/$1" ]] && grep -q -F -- "$2" "$TARGET/$1" || echo "  WARNING: $1 was kept without the UI tool: add $3"
  }
  ui_target="test-ui" ; [[ "$UI_LANG" == "Python" ]] && ui_target="ui-browsers"
  ui_missing Makefile "$ui_target:" "the '$ui_target' make target (from assets/templates/ui/$(basename "$UI_MAKE_FILE"))"
  [[ "$UI_LANG" == "Python" ]] && ui_missing pyproject.toml "pytest-playwright" \
    "the dev dependencies $(sed 's/^ *//; s/,$//' "$UI_PY_DEPS_FILE" | paste -sd' ' -)"
  ui_missing AGENTS.md "$UI_LINE" "the line '- $UI_LINE'"
fi
# A Makefile whose lists disagree with the tier and its overrides (or with doc-only) names what to set (design D-6).
if [[ "$DRY_RUN" -eq 0 ]]; then
  { grep -qxF "CHECKS = $SET_CHECKS" "$TARGET/Makefile" && grep -qxF -e "ADVISORY = $SET_ADVISORY" -e "ADVISORY =${SET_ADVISORY:+ $SET_ADVISORY}" "$TARGET/Makefile"; } \
    || echo "  WARNING: Makefile has other gate lists, or another order, than the settings give: set CHECKS = $SET_CHECKS and ADVISORY = $SET_ADVISORY"
  [[ -z "$ARCHETYPE_LINE" ]] || grep -qxF "$ARCHETYPE_LINE" "$TARGET/Makefile" \
    || echo "  WARNING: Makefile was kept without its archetype: add the line '$ARCHETYPE_LINE' (make check-setup reads it)"
fi
if [[ "$CODE" -eq 1 && "$DRY_RUN" -eq 0 ]]; then
  names "Assurance tier" "$ASSURANCE" \
    || echo "  WARNING: AGENTS.md was kept without the tier line: add '$ASSURANCE_LINE'"
fi
if [[ "$MAKEFILE_KEPT" -eq 1 && "$DRY_RUN" -eq 0 ]] && ! grep -q '^check-style:' "$TARGET/Makefile"; then
  echo "  WARNING: Makefile was kept without the style check: add the target 'check-style:' running 'python3 scripts/quality/check_style.py', and check-style to the prerequisites of check-all"
fi
[[ "$PRODUCT" -eq 1 && "$NEO4J" -eq 1 ]] && scaffold_neo4j_generators

# ---- 6. docs pillar (Antora) ----------------------------------------------
if [[ "$WITH_DOCS" -eq 1 ]]; then
  render "$TPL/docs/antora-playbook.yml.tmpl"       "$TARGET/docs/antora-playbook.yml"
  render "$TPL/docs/antora-playbook.local.yml.tmpl" "$TARGET/docs/antora-playbook.local.yml"
  render "$TPL/docs/antora.yml.tmpl"                "$TARGET/docs/antora.yml"
  render "$TPL/docs/stage_use_cases.py"             "$TARGET/docs/stage_use_cases.py"
  render "$TPL/docs/package.json.tmpl"              "$TARGET/docs/package.json"
  while IFS= read -r f; do
    rel="${f#"$TPL"/docs/}"; render "$f" "$TARGET/docs/$rel"
  done < <(find "$TPL/docs/modules" "$TPL/docs/supplemental-ui" -type f)
fi

# ---- 7. infra pillar ------------------------------------------------------
if [[ "$WITH_INFRA" -eq 1 ]]; then
  render "$TPL/infra/compose.yaml.tmpl"             "$TARGET/infra/compose.yaml"
  render "$TPL/infra/docker/Dockerfile.tmpl"        "$TARGET/infra/docker/Dockerfile"
  render "$TPL/infra/docker/Dockerfile.dockerignore" "$TARGET/infra/docker/Dockerfile.dockerignore"
  render "$TPL/infra/scripts/entrypoint.sh"         "$TARGET/infra/scripts/entrypoint.sh"
  chmod +x "$TARGET/infra/scripts/entrypoint.sh" 2>/dev/null || true
  render "$TPL/infra/env.example"                   "$TARGET/infra/.env.example"
  render "$TPL/infra/secrets.example"               "$TARGET/infra/.secrets.example"
fi

# ---- 8. CI pillar ---------------------------------------------------------
# CI runs only the light set as make targets (openspec validate --strict, lint, check-bindings);
# the heavy checks run locally through `make check-all`, in parallel. clarity-gate is NOT a CI step
# (human/agent semantic gate) — CI may only emit a reminder. See references/ci-and-infra.md.
if [[ "$WITH_CI" -eq 1 ]]; then
  # CI is a light lint for every archetype: the spec check and the linters (references/ci-and-infra.md).
  if [[ "$CODE" -eq 1 ]]; then
    render "$TPL/ci/ci.yaml.tmpl" "$TARGET/.github/workflows/ci.yaml"
  else
    render "$TPL/ci/ci-doc-only.yaml.tmpl" "$TARGET/.github/workflows/ci.yaml"
  fi
  [[ "$WITH_DOCS" -eq 1 ]] && render "$TPL/ci/docs.yaml.tmpl" "$TARGET/.github/workflows/docs.yaml"
  # _reusable-tests.yml is opt-in (public repositories only) — see references/ci-and-infra.md
fi

# ---- 8b. CD seam (deployable products only) -------------------------------
# R10: a deployable repo gets the CD/release templates owned by ci-cd-delivery — but per its §6,
# only AFTER DevOps ratification. Until then: a clearly-marked TODO stub + the boundary docs.
# Library / doc-only get no deploy workflow.
if [[ "$DEPLOYABLE" -eq 1 && "$ARCHETYPE" == "product" ]]; then
  render "$TPL/ci/deploy.yaml.stub.tmpl" "$TARGET/.github/workflows/deploy.yaml"
  [[ "$DRY_RUN" -eq 0 ]] && echo "  NOTE: deploy.yaml is a CD STUB (pending DevOps §6 ratification) — render the real template via the ci-cd-delivery skill."
fi

# ---- 8c. Release seam (library archetype) ---------------------------------
# A library publishes to PyPI via release-please + Trusted Publishing (OIDC). Content owned by the
# meaningfy-release skill; unlike the deploy seam it has no external (DevOps §6) block, so the real
# template is rendered. Needs a one-time PyPI/TestPyPI Trusted Publisher + a `release` GH environment.
if [[ "$WITH_CI" -eq 1 && "$ARCHETYPE" == "library" ]]; then
  render "$TPL/ci/release.yml.tmpl" "$TARGET/.github/workflows/release.yaml"
  [[ "$DRY_RUN" -eq 0 ]] && echo "  NOTE: release.yaml needs a one-time PyPI Trusted Publisher + 'release' environment — see the meaningfy-release skill."
fi

# ---- 9. lockfile ----------------------------------------------------------
# Generate uv.lock so `make install`, the Docker COPY, and CI caching all work.
if [[ "$DRY_RUN" -eq 1 ]]; then
  cat <<EOF

DRY RUN complete — nothing was written. Lines marked '+ create' are the gaps to close.
To apply only the missing pieces (never overwriting your files):
  $0 -p $PACKAGE -n "$PROJECT_NAME" -a $ARCHETYPE --skip-existing
For per-file migrations (strip [tool.*], lift src/ → top-level, reconcile AGENTS/CLAUDE),
see references/modernizing-existing-projects.md. For brownfield-as-a-shaped-change, see
references/modernizing-existing-projects.md; for the spine projection, references/spine-projection.md.
EOF
  exit 0
fi
if [[ "$NO_LOCK" -eq 1 ]]; then
  echo "  NOTE: skipped uv lock (--no-lock); run 'make lock' before 'make install'"
elif ! command -v uv >/dev/null 2>&1; then
  echo "  NOTE: uv is not installed (https://docs.astral.sh/uv/getting-started/installation/); install it, then run 'make lock' before 'make install'"
else
  echo "  running uv lock ..."
  ( cd "$TARGET" && uv lock >/dev/null ) && echo "  wrote uv.lock" \
    || echo "  NOTE: uv lock failed — run 'make lock' manually before 'make install'"
fi

cat <<EOF

Done. Next steps:
  1. cd "$TARGET" && make lock      # if uv.lock was not generated above
  2. make install                   # installs all dependency groups
  3. make check-all                 # the full local gate should be green
  4. Install the OpenSpec /openspec-* commands (core profile) so the spine is drivable:
       npx -y @fission-ai/openspec@$OPENSPEC_PIN init --tools claude --profile core
     (the meaningfy schema under openspec/schemas/meaningfy/ is already PINNED @ $OPENSPEC_PIN)
  5. Install the Meaningfy skillery (+ ponytail) so AGENTS.md's skill routing resolves:
       /plugin marketplace add meaningfy-ws/skillery#releases
       /plugin install meaningfy-core@meaningfy-skillery
       /plugin install meaningfy-building@meaningfy-skillery
       /plugin marketplace add DietrichGebert/ponytail && /plugin install ponytail@ponytail
  6. Work the Definition-of-Done in SKILL.md "Before you hand over", then shape your first EPIC with
     /openspec-propose -> openspec/changes/<id>/proposal.md (EPIC) + design.md/tasks.md (PLAN);
     gate the PLAN with clarity-gate (≥9/10) before /openspec-apply-change.
EOF

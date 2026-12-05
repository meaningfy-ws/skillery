# Tool run: Vale on `docs/`

Task 1.3 of `activity-test-profiles` (design D-7, D-8). Scratch run; nothing under `quality/` was
written. Paths in scratch are shown as `<scratch>`.

| Field | Value |
|---|---|
| Date | 2026-12-04 |
| Commit | `8d9b738` (`develop`) |
| Tool | Vale 3.29.0 (latest stable, released 2026-11-26), `vale_3.29.0_Linux_64-bit.tar.gz` from the `errata-ai/vale` GitHub release; licence MIT |
| Sync | `<scratch>/vale-bin/vale sync --config <scratch>/run/vale.ini` (4 packages, about 1 s) |
| Command (repo root) | `<scratch>/vale-bin/vale --config <scratch>/run/vale.ini --glob='*.md' --output=JSON --no-exit docs` |
| Run time | 1.58 s wall clock |
| Scope | 90 `.md` files under `docs/`; 81 with findings (the 9 rule files in `docs/rules/` are front matter only, so 0) |
| Total | **10,410 findings**: 1,160 error, 2,071 warning, 7,179 suggestion |

## Packages

The package repositories now live under the `vale-cli` organisation; `errata-ai/<name>` redirects.

| Package | Tag (latest release) | Source in `Packages =` | Licence | Findings |
|---|---|---|---|---|
| Microsoft | v0.15.2 | `https://github.com/vale-cli/Microsoft/releases/download/v0.15.2/Microsoft.zip` | MIT | 3,560 |
| Google | v0.7.2 | `https://github.com/vale-cli/Google/releases/download/v0.7.2/Google.zip` | MIT | 4,329 |
| write-good | v0.5.0 | `https://github.com/vale-cli/write-good/releases/download/v0.5.0/write-good.zip` | MIT | 2,361 |
| proselint | v0.4.0 | `https://github.com/vale-cli/proselint/releases/download/v0.4.0/proselint.zip` | BSD-3-Clause | 160 |

Configuration (`<scratch>/run/vale.ini`): `StylesPath = styles`, `MinAlertLevel = suggestion`, the
four addresses above in `Packages`, and `[*.md] BasedOnStyles = Microsoft, Google, write-good,
proselint`. Licences are the SPDX ids GitHub reports for each package repository.

## D-8 facts, checked against Vale 3.29.0

| Fact | Result | Evidence |
|---|---|---|
| (a) `vale sync --config <ini>` writes to `<StylesPath>/<Package>/` | **Confirmed** | `Packages = write-good` (by name) synced to `<scratch>/fact-a/styles/write-good/` (`Passive.yml`, `Weasel.yml`, `meta.json`, ...); the four release zips synced to `<scratch>/run/styles/{Microsoft,Google,write-good,proselint}/`. `StylesPath` is resolved relative to the ini. |
| (b) `Packages` takes an archive address, also at a tag or commit | **Confirmed for a release zip at a tag; different for a commit** | The four tag-pinned release-asset zips above sync and load. A commit archive (`https://github.com/vale-cli/proselint/archive/<40-char sha>.zip`, the commit of v0.4.0) syncs without error but lands as the whole repository in `styles/proselint-<sha>/` with the style one level down in `proselint-<sha>/proselint/`; linting then fails with `E201 Style 'proselint' isn't on the StylesPath`. A commit pin therefore does not work for these packages; the release tag does (as the `quality-checks` delta already states). |
| (c) single rules can be enabled or disabled | **Confirmed** | With no `BasedOnStyles` and `Microsoft.Passive = YES`, a probe file gives only `Microsoft.Passive` ("'was written' looks like passive voice"). With `BasedOnStyles = Microsoft` and `Microsoft.Passive = NO`, the same file gives `Microsoft.We`, `Microsoft.Adverbs`, `Microsoft.Wordiness` and no `Microsoft.Passive`. |

Side note: on its first run Vale created empty default directories in the user's XDG config and data
homes (`vale/` and `vale/styles/`) and adds the latter to the `StylesPath` it searches. They stayed
empty; a pinned run should not rely on them.

## Counts per rule (all 74 rules with findings)

Severity is the rule's own level in its package.

| Rule | Severity | Findings |
|---|---|---|
| `Google.Parens` | suggestion | 1493 |
| `write-good.E-Prime` | suggestion | 1361 |
| `Google.Semicolons` | suggestion | 770 |
| `Microsoft.Semicolon` | suggestion | 770 |
| `Google.Acronyms` | suggestion | 468 |
| `Microsoft.Acronyms` | suggestion | 468 |
| `Microsoft.Terms` | warning | 449 |
| `Google.Passive` | suggestion | 447 |
| `Microsoft.Passive` | suggestion | 447 |
| `write-good.Passive` | warning | 447 |
| `write-good.Adverbs` | warning | 336 |
| `Google.Contractions` | suggestion | 306 |
| `Microsoft.Contractions` | error | 306 |
| `Microsoft.SentenceLength` | suggestion | 256 |
| `Microsoft.Dashes` | error | 204 |
| `Google.EmDash` | error | 201 |
| `write-good.TooWordy` | warning | 155 |
| `proselint.CurlyQuotes` | error | 143 |
| `Microsoft.Vocab` | suggestion | 125 |
| `Microsoft.Headings` | suggestion | 114 |
| `Google.Headings` | warning | 112 |
| `Google.OxfordComma` | warning | 106 |
| `Microsoft.Quotes` | error | 85 |
| `Google.Quotes` | error | 83 |
| `Google.WordListCase` | warning | 65 |
| `Microsoft.OxfordComma` | suggestion | 65 |
| `Google.Colons` | warning | 61 |
| `Google.WordList` | warning | 59 |
| `Google.We` | warning | 48 |
| `Microsoft.We` | warning | 48 |
| `write-good.Weasel` | warning | 47 |
| `Microsoft.Adverbs` | warning | 45 |
| `Microsoft.QuestionMarks` | suggestion | 35 |
| `Microsoft.HeadingAcronyms` | warning | 32 |
| `Microsoft.HeadingColons` | error | 21 |
| `Google.Anthropomorphism` | suggestion | 17 |
| `Google.OptionalPlurals` | error | 13 |
| `Microsoft.Plurals` | error | 13 |
| `Google.FirstPerson` | warning | 12 |
| `Microsoft.FirstPerson` | warning | 12 |
| `Google.Spelling` | warning | 11 |
| `Google.Will` | warning | 11 |
| `Google.GenderBias` | error | 10 |
| `Google.LyHyphens` | error | 10 |
| `Microsoft.GenderBias` | error | 10 |
| `Microsoft.Hyphens` | warning | 10 |
| `Google.Latin` | error | 9 |
| `Microsoft.Wordiness` | suggestion | 9 |
| `Microsoft.Foreign` | error | 8 |
| `write-good.ThereIs` | error | 8 |
| `proselint.PhrasalAdjectivesLy` | error | 7 |
| `Google.Timeless` | suggestion | 6 |
| `Microsoft.Accessibility` | suggestion | 6 |
| `Microsoft.Uppercase` | suggestion | 6 |
| `Google.ExcessiveClaims` | suggestion | 5 |
| `Microsoft.Auto` | error | 5 |
| `Microsoft.Avoid` | error | 4 |
| `write-good.So` | error | 4 |
| `Google.Units` | error | 3 |
| `proselint.Diacritical` | error | 3 |
| `write-good.Illusions` | warning | 3 |
| `Google.Jargon` | suggestion | 2 |
| `Microsoft.Militaristic` | suggestion | 2 |
| `proselint.Spelling` | error | 2 |
| `proselint.Very` | error | 2 |
| `Google.Spacing` | error | 1 |
| `Microsoft.DateOrder` | error | 1 |
| `Microsoft.GeneralURL` | warning | 1 |
| `Microsoft.Jargon` | suggestion | 1 |
| `Microsoft.Spacing` | error | 1 |
| `Microsoft.UIVerbs` | warning | 1 |
| `proselint.Greylist` | error | 1 |
| `proselint.LexicalIllusions` | error | 1 |
| `proselint.Uncomparables` | error | 1 |

Overlap: one defect is often flagged by two or three packages (passive voice 447 times each by
Google, Microsoft and write-good; semicolons, acronyms, contractions and `We` twice each). The
files with most findings are `docs/skill-inventory.md` (1,005, a generated file),
`docs/development/README.md` (628) and `docs/practice/ai-coding/build-lifecycle.md` (448).

## Examples (the 20 rules with most findings)

Three files per rule: the first, middle and last file with a finding, in path order.

**`Google.Parens`** (1493 in 79 files): `docs/development/README.md:10`, `docs/practice/ai-coding/playbooks/solution-builder.md:13`, `docs/use-cases.md:28`, all "Use parentheses judiciously."

**`write-good.E-Prime`** (1361 in 81 files)
- `docs/development/README.md:3`: 'are' is a form of 'to be'
- `docs/practice/ai-coding/playbooks/solution-builder.md:6`: 'are' is a form of 'to be'
- `docs/use-cases.md:7`: 'is' is a form of 'to be'

**`Google.Semicolons`** (770 in 76 files): `docs/development/README.md:13`, `docs/practice/ai-coding/playbooks/solution-architect.md:6`, `docs/use-cases.md:104`, all "Use semicolons judiciously."

**`Microsoft.Semicolon`** (770 in 76 files): the same three lines, all "Try to simplify this sentence."

**`Google.Acronyms`** (468 in 58 files)
- `docs/development/README.md:31`: Spell out 'SKILL', if it's unfamiliar to the audience.
- `docs/practice/ai-coding/playbooks/developer.md:17`: Spell out 'PLAN', if it's unfamiliar to the audience.
- `docs/use-cases.md:114`: Spell out 'DEC', if it's unfamiliar to the audience.

**`Microsoft.Acronyms`** (468 in 58 files): the same three lines, "'SKILL' / 'PLAN' / 'DEC' has no definition."

**`Microsoft.Terms`** (449 in 51 files): `docs/development/README.md:26`, `docs/environment/sales-agent.md:1`, `docs/use-cases.md:28`, all "Prefer 'personal digital assistant' over 'agent'."

**`Google.Passive`** (447 in 74 files)
- `docs/development/README.md:3`: In general, use active voice instead of passive voice ('are conceived').
- `docs/practice/ai-coding/playbooks/solution-builder.md:44`: ... ('is reported').
- `docs/use-cases.md:129`: ... ('be recorded').

**`Microsoft.Passive`** (447 in 74 files): the same three lines, "'are conceived' / 'is reported' / 'be recorded' looks like passive voice."

**`write-good.Passive`** (447 in 74 files): the same three lines, "... may be passive voice".

**`write-good.Adverbs`** (336 in 67 files)
- `docs/development/README.md:41`: 'exactly' can weaken meaning
- `docs/environment/vault-assistant.md:6`: 'only' can weaken meaning
- `docs/use-cases.md:104`: 'only' can weaken meaning

**`Google.Contractions`** (306 in 70 files)
- `docs/development/README.md:4`: Use 'didn't' instead of 'did not'.
- `docs/practice/ai-coding/playbooks/developer.md:3`: Use 'isn't' instead of 'is not'.
- `docs/use-cases.md:124`: Use 'where's' instead of 'Where is'.

**`Microsoft.Contractions`** (306 in 70 files): the same three lines and messages.

**`Microsoft.SentenceLength`** (256 in 58 files): `docs/development/README.md:3`, `docs/practice/ai-coding/test-suite-audit.md:30`, `docs/use-cases.md:7`, all "Try to keep sentences short (< 30 words)."

**`Microsoft.Dashes`** (204 in 30 files): `docs/development/README.md:4`, `docs/environment/mcp-setup.md:7`, `docs/skill-inventory.md:8`, all "Remove the spaces around ' — '."

**`Google.EmDash`** (201 in 29 files): `docs/development/README.md:4`, `docs/environment/global-prompt.md:4`, `docs/skill-inventory.md:8`, all "Don't put a space before or after a dash."

**`write-good.TooWordy`** (155 in 60 files)
- `docs/development/README.md:12`: 'it is' is wordy or unneeded
- `docs/practice/ai-coding/usage-reports/2026-11-22.md:79`: 'Monitor' is wordy or unneeded
- `docs/skill-inventory.md:884`: 'it is' is wordy or unneeded

**`proselint.CurlyQuotes`** (143 in 36 files): `docs/development/README.md:38`, `docs/practice/ai-coding/usage-reports/2026-11-22.md:158`, `docs/use-cases.md:109`, all "Use curly quotes “”, not straight quotes ""."

**`Microsoft.Vocab`** (125 in 46 files)
- `docs/development/README.md:98`: Verify your use of 'against' with the A-Z word list.
- `docs/practice/ai-coding/usage-reports/2026-11-22.md:43`: Verify your use of 'Avg' with the A-Z word list.
- `docs/use-cases.md:119`: Verify your use of 'above' with the A-Z word list.

**`Microsoft.Headings`** (114 in 51 files)
- `docs/development/README.md:1`: 'Skills and Agents Development Method' should use sentence-style capitalization.
- `docs/practice/ai-coding/playbooks/solution-shipper.md:1`: 'Solution Shipper: playbook' should use sentence-style capitalization.
- `docs/use-cases.md:22`: 'coding' should use sentence-style capitalization.

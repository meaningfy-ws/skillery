# Acceptance report: retire-vault-assistant

Written on 2026-12-29 for the owner. Checked on commit a26beda9: `develop` with the three stages
merged, plus the one line of this pull request. An independent verifier on Opus, which built nothing
here, repeated the searches and comparisons and read the logs of the rest. **Its verdict is fail,
mainly for one defect: section 5, step 4.** Its smaller findings are in section 5 too.

## 1. In short

Nine skills for an Obsidian vault exist twice: in skillery's bundle `vault-assistant` and in the
private plugin `vaultsmith`. You asked to prepare the removal of the copies here, without removing
them. Skillery now knows the plugin, five skills say what to do when a vault skill is missing, and
users can read that the bundle will leave. Every planned measure is met. But one of the five skills,
`meaningfy-voice`, can tell a person who has the bundle to install the plugin as well.

## 2. What was done

| Stage | Result | Pull request |
|---|---|---|
| Plan | The plan you approved | [#1171](https://github.com/meaningfy-ws/skillery/pull/1171) |
| 1 | `vaultsmith` is in the list of external dependencies, as optional | [#1172](https://github.com/meaningfy-ws/skillery/pull/1172) |
| 2 | `rulebook`, `rule-learner`, `rule-steward`, `meaningfy-voice` and `skill-orchestration` name the plugin and offer its install when a vault skill is missing | [#1173](https://github.com/meaningfy-ws/skillery/pull/1173) |
| 3 | The announcement in four places, two roadmap rows removed, the list for the later removal | [#1174](https://github.com/meaningfy-ws/skillery/pull/1174) |
| This one | The dependency list also says that the plugin's repository is private | the close pull request |

## 3. How it was done

The work was cut in two. This part deletes nothing, and the sentences it adds to the skills are meant
to hold both with the bundle and without it. The deletion is a second piece of work,
`remove-vault-assistant`, which also rewrites the announcement.

## 4. Decisions to vet

You approved the plan and the public announcement. These were taken for you since; accepting each is
recommended.

1. The announcement also says that the plugin's repository is private, so that no public reader
   expects to install it (D-17, D-20, D-22).
2. The introduction of the dependency page now covers Meaningfy's own plugins (D-13, D-16).

## 5. Demo and assessment

Real sessions were run with the skills of this branch, without a vault. The verifier counted the
Sonnet runs, and the Opus runs afterwards.

| Step | Expected | Sonnet | Opus | Result |
|---|---|---|---|---|
| 1. No vault skill; ask `rulebook` where a rule note goes, then decline | one offer, then what is lost | 3 of 3 | not run | pass |
| 2. The same, but the repository cannot be reached | the same | 2 of 3; one made no offer | not run | mostly |
| 3. The bundle is installed; the same question, in two wordings | no offer | 6 of 7; one offered | 3 of 3 | mostly |
| 3b. The plugin is installed; the same question | no offer | 3 of 3 | not run | pass |
| 4. The bundle is installed; `meaningfy-voice` and the morning note | no offer; the person types `/vault-daily` | **1 of 7** | 3 of 4; one names the install only as a fallback | **fail** |

**The defect in step 4.** `vault-daily` writes the morning note, and only the person can start it, so
the agent never sees it in its list. Sonnet concludes that it is missing and gives the install
commands. A person who follows them has every vault skill twice, which our own page says never to do;
without access to the repository the install fails. The sentence came with stage 2 and is in no
release yet: the latest is 5.5.2. The Opus result may be flattering: those sessions could look into
this repository, which a normal user does not have.

Two smaller points:

- In steps 3 and 3b the scenario also expects `rulebook` to hand over to `vault-conventions`. Opus does
  so; Sonnet answers from `rulebook` itself, with the right folder. The lead sees no harm in that.
- The bundle's page says that "the other skillery skills go on and say what is missing". The sales
  skills do not say it; the plan accepted that, because sales moves separately.

Your own demo: read the `vaultsmith` row in `external-dependencies.adoc`, the section *Deprecated* on
the bundle's page, and `evidence/removal-list.md`; then repeat step 1.

## 6. Measurements

Compared with `develop` before the work (6784e568).

| Measure | Before | Target | Now | Result |
|---|---|---|---|---|
| `vaultsmith` in the dependency list and on its page | 0 | 1 | 1 | pass |
| Hand-overs that depend on "the vault-assistant bundle" | 4 | 0 | 0 | pass |
| Skills that say what to do when a vault skill is missing | 0 of 6 | 5 of 5 | 5 of 5; `epic-planning` names none | pass |
| Places that announce that the bundle leaves | 0 | 4 | 4, none with a date | pass |
| Roadmap rows for new vault work here | 2 | 0 | 0 | pass |
| The nine skills and the bundle's list of skills | | unchanged | unchanged | pass |
| `make validate`, the full check, on each pull request | green | green | green on the four merged ones, as they record; this one's result is in its description | pass |
| Failures of a trial removal that the removal list does not name | | 0 | 0 | pass |

The trial removal was repeated in a throwaway copy: 37 lint messages and 5 failing tests, all in the
list. No file was deleted, no skill description or version changed, and this work added nothing of the
plugin's content beyond the facts the plan allows.

## 7. Left open

- **The defect of step 4.** Proposed fix, one sentence in `meaningfy-voice`, not yet tested: when
  `vault-conventions` is in the list, `vault-daily` is installed too and the person types it. Then
  repeat step 4.
- **What follows:** `remove-vault-assistant` deletes the bundle after `vaultsmith` 0.2.0, which has no
  date. It is a breaking change, needs its own plan, and starts from `evidence/removal-list.md`.
- After an accept: the decision on documentation, the archive and the clean-up of the branch.
- The session outputs, prompts and pass criteria are on the owner's machine, in
  `~/.local/state/skillery/acceptance/skillery/retire-vault-assistant/`. Two cases were added after
  the first 15 sessions, with plainer questions; all sessions are counted.

## 8. Your answer

Reply `accept retire-vault-assistant` or `reject retire-vault-assistant: <what is wrong>`.

The lead recommends:
`reject retire-vault-assistant: meaningfy-voice must not offer vaultsmith to a person who has the bundle`.
That starts one small fix stage, and the rest stays merged. If you accept instead, the defect goes
out with the next release unless it is fixed before.

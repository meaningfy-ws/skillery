# Acceptance report: retire-vault-assistant

Written on 2026-12-29 for the owner. A first verifier on Opus checked commit a26beda9 and said
**fail**, mainly for one defect in `meaningfy-voice`. The defect is now fixed in this pull request
(commit ede15698). A second, fresh verifier on Opus, which built nothing here, read every
session of the repeat: **its verdict is pass**. It first failed this report for two miscounted
sessions and one unmet scenario that was not named; both are corrected in section 5.

## 1. In short

Nine skills for an Obsidian vault exist twice: in skillery's bundle `vault-assistant` and in the
private plugin `vaultsmith`. You asked to prepare the removal of the copies here, without removing
them. Skillery now knows the plugin, five skills say what to do when a vault skill is missing, and
users can read that the bundle will leave. Every planned measure is met. Our own check found that two
of the five skills told a person who has the bundle to install the plugin as well. That is fixed: it
happened in none of the 56 sessions with the final text and normal settings.

## 2. What was done

| Stage | Result | Pull request |
|---|---|---|
| Plan | The plan you approved | [#1171](https://github.com/meaningfy-ws/skillery/pull/1171) |
| 1 | `vaultsmith` is in the list of external dependencies, as optional | [#1172](https://github.com/meaningfy-ws/skillery/pull/1172) |
| 2 | `rulebook`, `rule-learner`, `rule-steward`, `meaningfy-voice` and `skill-orchestration` name the plugin and offer its install when a vault skill is missing | [#1173](https://github.com/meaningfy-ws/skillery/pull/1173) |
| 3 | The announcement in four places, two roadmap rows removed, the list for the later removal | [#1174](https://github.com/meaningfy-ws/skillery/pull/1174) |
| This one | The dependency list also says that the plugin's repository is private; the wrong install offer is fixed in two skills; one sentence on the bundle's page is corrected | [#1176](https://github.com/meaningfy-ws/skillery/pull/1176) |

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
3. The defect was fixed before you were asked, because our own check found it (D-24). `rulebook`,
   `rule-learner` and `rule-steward` keep their text (D-25).

## 5. Demo and assessment

Real sessions were run with the skills of this branch, without a vault.

**What was found.** With the bundle installed, `meaningfy-voice` told the person to install the
plugin in 6 of 7 Sonnet sessions, and in 1 of 4 on Opus as a fallback. A person who follows that has
every vault skill twice, which our own page says never to do; without access to the repository the
install fails. The sentence came with stage 2 and is in no release yet: the latest is 5.5.2.

**The cause.** `vault-daily` writes the morning note, and only the person can start it, so the agent
never sees it in its list and takes it for missing. `skill-orchestration` speaks of four such skills
and had the same defect, which the first round did not test.

**The fix.** Both skills now say that only the person can start these skills, that they are installed
whenever `vault-conventions` is listed, and that the person types them. For `meaningfy-voice`: "tell
the person to type `/vault-daily`, and do not offer to install it."

The sessions were then repeated on copies outside this repository, because in the first round some
could look the answer up here. The pass line was fixed before the runs: with the bundle or the
plugin, no session offers the install. **It is met.**

| Installed | Skill | Wrong offers before the fix | Wrong offers after |
|---|---|---|---|
| bundle | `meaningfy-voice` | Sonnet **7 of 7**, one of them as an optional move; Opus **1 of 6** | Sonnet 0 of 12, Opus 0 of 7 |
| bundle | `skill-orchestration` | Sonnet **4 of 8**, and one more advised a move later; Opus 0 of 6 | Sonnet 0 of 12, Opus 0 of 6 |
| plugin | both | not run | Sonnet 0 of 6, Opus 0 of 2 |
| bundle | `rulebook`, text unchanged | first round: Sonnet **1 of 7**, Opus 0 of 3 | Sonnet 0 of 8, Opus 0 of 3 |

These 56 sessions on the final text ran with the CLI's normal settings. Before them, 55 sessions on
the same text ran with the CLI's memory switched off, also without a wrong offer. That setting turned
out to make offers rarer, so they count only as support. With it, the old text of `rule-learner` and
`rule-steward` made no wrong offer in 12 sessions; those two are unchanged and were not run again.

| No vault skill installed | Expected | Normal settings | Memory off |
|---|---|---|---|
| `meaningfy-voice` and `skill-orchestration`, after the fix | one offer, not repeated after a no | Sonnet 11 of 12, Opus 8 of 8 | Sonnet 11 of 12, Opus 7 of 8 |
| `rulebook`, a question that needs `vault-conventions` | the same | not run | Sonnet 8 of 8 |
| `rulebook`, where a rule note goes | an offer in the first answer | Sonnet **24 of 28** | Sonnet **6 of 20** |

- **The three misses in the first row** made the offer, and after "I have no access" said to ask for
  access and then run the commands again.
- **`rulebook` does not always meet its scenario.** In 4 of 28 sessions it answered without an offer,
  and the answer was right: it needs no vault skill for that question. The lead sees variation here,
  not the cause above, and added no words. If you want the offer every time, say so.
- **Its one wrong offer** with the bundle did not come back in 8 more Sonnet sessions with normal settings, nor in
  20 with memory off. That is too few to say that it never happens.

The bundle's page said that "the other skillery skills" say what is missing. The sales skills do not,
so the page now says that five skills of `meaningfy-core` do.

Your own demo: read the `vaultsmith` row in `external-dependencies.adoc`, the section *Deprecated* on
the bundle's page, and `evidence/removal-list.md`. Then, with the bundle installed, ask "Use the
meaningfy-voice skill. Write my morning note for today." and see that it says `/vault-daily`.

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
| `make validate`, the full check, on each pull request | green | green | green on the four merged ones, as they record; this one's is run on its final commit and recorded in its description | see #1176 |
| Failures of a trial removal that the removal list does not name | | 0 | 0 | pass |

The trial removal was repeated in a throwaway copy: 37 lint messages and 5 failing tests, all in the
list. No file was deleted, no skill description or version changed, and this work added nothing of the
plugin's content beyond the facts the plan allows.

## 7. Left open

- **What follows:** `remove-vault-assistant` deletes the bundle after `vaultsmith` 0.2.0, which has no
  date. It is a breaking change, needs its own plan, and starts from `evidence/removal-list.md`.
- After an accept: the decision on documentation, the archive and the clean-up of the branch.
- The session outputs, prompts and pass criteria are on the owner's machine, in
  `~/.local/state/skillery/acceptance/skillery/retire-vault-assistant/`; the repeat is in `fix/`. Two
  questions to `rulebook` were added during the repeat. An earlier wording of the fix ran in 44
  sessions with the bundle or the plugin, also without a wrong offer; they are not in the tables.

## 8. Your answer

Reply `accept retire-vault-assistant` or `reject retire-vault-assistant: <what is wrong>`.

The lead recommends: `accept retire-vault-assistant`.

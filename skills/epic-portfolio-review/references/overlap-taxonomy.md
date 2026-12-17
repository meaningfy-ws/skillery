# Overlap taxonomy

The nine kinds of overlap and conflict between open EPICs, as observed in the review of
2026-12-16. In the diagnose phase, name each overlap of a cluster by its kind; the kind says where
to look and what the owner is asked to decide.

| Kind | Example | How it is found | How it is resolved |
|---|---|---|---|
| Duplicate mechanism | three run routes and three approval ledgers in one cluster | read the EPICs of a cluster side by side for the same verb on the same artefact | the main EPIC keeps one mechanism; the others are cut or deferred (a merge is a cut) |
| Conflicting system of record | Langfuse in one EPIC, local transcripts in another, for the same evidence | list each EPIC's store of record per artefact; two stores for one artefact conflict | the owner picks one store; the other EPIC's decision is superseded in the re-shape |
| Open EPIC contradicts a delivered one | an open EPIC's DEC ids against the DEC ids of a change archived the same day | PF-4 lists the archived changes the EPIC never names; read their decisions | the re-shape cites the delivered decisions and drops or revises the contradicting ones |
| Same check twice | one edge checked under two requirement ids in two EPICs | grep the requirement and check names of one EPIC in the others | the check stays in the main EPIC; the other requirement is removed or points to it |
| Id coupling | placeholders naming a candidate id break when candidates merge | grep the live changes for each candidate id before a merge | the lead lists the renames; ids are renamed across folders after the owning subagent finished |
| Inverted dependency note | "the scores rest on" an EPIC that in fact depends on the scorer | for each `starts_after`, name what the later EPIC reads from the earlier one | the note is turned round or removed; the roadmap order follows what is read |
| Work merged outside its EPIC | a commit landing an EPIC's draft text outside its protocol | PF-2 lists open EPICs with work landed; read the commits that touch their paths | a live defect ships as a direct PR, recorded in the task that owns it |
| Stale cross-reference | archived siblings cited as open; anchors into generated pages; line numbers | PF-3 and PF-7 flag the names; read the cited lines | a status correction, applied and listed; a re-shape cites DEC and task ids, never line numbers |
| Id-space collision | design ids D-9, D-10 against delivery ids D-9 to D-14 in one change | list the id prefixes and ranges of each id family in a change | one family is renumbered or given its own prefix in the re-shape |

The facts report (PF-1 to PF-8) finds the status and reference kinds; the mechanism, record and
dependency kinds need the read of the diagnose phase.

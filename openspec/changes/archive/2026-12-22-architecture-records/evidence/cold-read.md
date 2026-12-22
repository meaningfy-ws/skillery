# Cold read: `docs/development/architecture-records.md`

2026-12-22, one fresh agent with the draft page, on a new scaffold and on a scaffold made before this
change. Read once; the fixes below were not read again. Vale was not run (not installed).

| Step | What happened | Fix |
|---|---|---|
| Find, add, check, query | Worked as written | `query.py` goes in the project root; the base of each `file` column is stated |
| Re-run the scaffold | No command given; more files added than said | Full command; wording of what it adds |
| Copy the page and ADRs | Merge or overwrite unclear; old ADR keeps a status table | Keep the `include::` blocks, replace ADR-0001, drop status tables |
| Tables to rows | No status to give a moved row | Start as `draft` |
| Links | Links from the moved pages not covered | `ROOT:` prefix |
| Playbooks | The old file has `start_path: docs` | Name the line to replace |
| `CHECKS` | The printed list names a target the old `Makefile` lacks | Copy missing targets |
| End of the move | No final check | `make check-records` |

The adversarial read (maintainer role) added: a kept tier registry has no `records` line (step 7),
the slug is not the project name, and a failed render leaves the earlier file. It found nothing in
`CHANGELOG.md`, the two index rows or the UC-W19 edit.

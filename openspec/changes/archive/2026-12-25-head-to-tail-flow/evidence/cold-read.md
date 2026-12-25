# Cold read: `architecture-records.adoc`, sections 1 to 3

A fresh agent, given only the page, walked through the steps without running the commands.

| Step | What it did | Stuck | Fix |
|---|---|---|---|
| Find the records | opens the tables and the decision pages | no | |
| Add or edit a row | writes the columns; compares with the example | partly: the example row ends before the last columns | none: outside the changed text |
| Run the check | `make check-records` | minor: the two progress lines are not shown; it relied on exit 0 | none: outside the changed text |
| Record a reading | `make page-read` | no | |
| Check the use case files | `make check-specs` | no | |
| Look for a missing row before accepting | compares two tables with the code | partly: which table holds what, and what counts as a module | the text names the rows each table needs and what to do about a missing one |

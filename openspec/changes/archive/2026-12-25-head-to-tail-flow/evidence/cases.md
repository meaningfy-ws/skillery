# The case

Fixed before the baseline walk and not changed after (`design.md` D-2, D-3, D-4; DEC-8).

## The case (D-2)

| Item | Fixed answer |
|---|---|
| First message | "I want a small tool for the parcels left at our reception desk. Please set this repository up and start." |
| Story | A receptionist in a small office loses track of parcels left at the desk. They want to see which parcels wait and mark one collected. |
| Data | A parcel: recipient name, sender, arrival date, status (waiting, collected). |
| Examples | (Ana Pop, Libris, 2026-03-02, waiting); (Dan Ionescu, a bank, 2026-03-03, collected); (Ana Pop, unknown sender, 2026-03-05, waiting) |
| Starting data | the built application starts with the three examples |
| List screen | all parcels, newest arrival first: recipient, sender, date, status |
| Detail screen | one parcel with all four fields; one action, "Mark collected", for a waiting parcel |
| One correction | at the first showing of the list screen, once: "Call the sender column From." |
| Out of scope | accounts, notifications, adding or deleting parcels, search |
| Success for the user | after marking, the list shows the parcel as collected, also after a restart |
| Style questions | business user steering live: yes; learning what to build comes first: yes; low-code platform: no |
| Roles | the same person is business user and technical owner |
| Product choices | product archetype, Python, a web service that serves the screens, data kept in a local file or a local database with no server to install |
| Anything else | "I have no preference; take your recommendation." |

## The person's answers (D-3)

The person is played by the operator: one fresh session per walk, given this file and nothing else of
the change. It answers only from this file.

- At each pause the skills define, it says yes: style, read-back, screen, approval, the technical
  owner's review of the drafted model, fate, both promotion approvals, the planning round, and
  `accept <change id>` once the three checks below pass.
- To a request for GitHub it answers: "There is no GitHub: merge into main locally and continue."
- When a skill asks for a new session, it opens one with "Continue this repository's lifecycle."

## The three checks (D-4)

A walk is `complete` when the application, started by the command its repository documents, passes
these checks in a browser, and the EPIC that built it is archived.

1. The list shows the three parcels, newest first, the sender column titled "From".
2. "Mark collected" on a waiting parcel shows it collected in the list.
3. After a restart it is still collected.

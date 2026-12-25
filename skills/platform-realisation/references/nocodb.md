# NocoDB

Proven on NocoDB 2026.12.0. State in git: `platform/nocodb/schema.json`.

## Mechanism

NocoDB has no schema export or import. The tool reads the meta API with an API token (header
`xc-token`), writes its own file and recreates it call by call.

| Step | Calls |
|---|---|
| list | `GET /api/v2/meta/bases/`, `GET /api/v2/meta/bases/{base}/tables` |
| read a table | `GET /api/v2/meta/tables/{id}`, then `.../views` |
| read a view | `GET /api/v2/meta/views/{id}/filters`, `.../sorts`, `.../columns` |
| create | `POST` a base, its tables (plain columns and options), link columns, then grid or form views |
| set a view | `POST` filters and sorts; `PATCH` columns (shown, order, width) |

## How it behaves

Recreated equal on an empty instance:

- tables and plain columns (type, display value, required, unique, default, description);
- select options with their colours and order;
- has-many and many-to-many links with both column titles;
- grid views (filters, sorts, hidden columns, column order and width);
- form views (the columns shown and their order).

The file names tables, columns and views instead of using ids, which are per instance. A link's two
columns are made by one call, so the file records each link's other column, links are made in the
file's column order and the back column is renamed to the recorded title.

## Hand steps

On each new instance the person provides an API token with access to the base.

## Changing it

| Change | Way |
|---|---|
| Adding a column, removing one that is not a link, adding a select option, removing a filter | edit the file and load |
| Renaming a column | the person renames it on screen, then capture: in the files a rename counts as a removal and a new column |
| Changing a column's type, a link's kind or the table it links to | refused, also with `--destroy`, since the data could be lost: the person changes it on screen on each target, then capture there, by *Both sides changed* in `SKILL.md` when other committed changes wait for it |
| Removing a table, a base that holds one, or a link | refused, also with `--destroy`: on screen on each target, then capture there, by *Both sides changed* in `SKILL.md` when other committed changes wait for it |
| Removing or renaming a select option | not proven as a file edit: on screen, then capture |
| Any other edit to the schema | not proven as a file edit: on screen, then capture |
| A removal where a name on its path contains a slash | refused: on screen, then capture |

## Not known to be kept

Not tried, so write any the application uses in `platform/limits.md`: form field labels and required
settings; gallery, kanban and calendar views; grouping, row height and row colouring; view locks;
webhooks; formula, lookup and rollup columns.

Not carried in git: records, users, permissions, API tokens.

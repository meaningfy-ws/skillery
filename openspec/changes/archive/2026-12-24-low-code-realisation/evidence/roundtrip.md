# Round-trip trial (D-5, DEC-4)

Run on 2026-12-24 on the disposable instances of `tests/platform/compose.yaml` (n8n 3.6.8, NocoDB
2026.12.0, Appsmith CE v2.8.3), with the fixture of `tests/platform/fixtures.py` on A. Fixture data
only. Raw responses kept for the adapter tests are under `saved/`; in the Appsmith export the value of
the `xc-token` header is replaced by `<redacted>`.

## Result

| Platform | Candidate chosen (D-5) | Equal after capture A, load into empty B, capture B | Wired |
|---|---|---|---|
| n8n | 1: CLI `export:workflow` / `import:workflow`, with the public API for activity, credentials and removal | yes, after the normalisation below | yes |
| Appsmith | 1: the instance's HTTP export and import of an application, then publish | yes: the edit-mode content is identical once data source settings are dropped | yes |
| NocoDB | 1: read and recreate tables, fields, links and views over the meta API, with the tool's own schema file | yes for what was tried, after the normalisation below | yes |

## n8n

### Commands

| Step | Command |
|---|---|
| capture | `<cli> export:workflow --all --separate --output=<dir>` (`<cli>` here: `docker exec <container> n8n`); copy `<dir>` out |
| load | copy the files in; `<cli> import:workflow --separate --input=<dir>` |
| activate | `POST /api/v1/workflows/{id}/activate` |
| connections present | `GET /api/v1/credentials` (name, type, id; no secret values) |
| remove | `POST /api/v1/workflows/{id}/archive`, then `DELETE /api/v1/workflows/{id}` |

### What was observed

- Capture A, import into an empty B, capture B: the only difference outside the volatile fields is
  `active` (`true` on A, `false` on B). The workflow id is preserved; a second import changes nothing.
- **Volatile fields** to drop: `createdAt`, `updatedAt`, `versionId`, `activeVersionId`,
  `versionCounter`, `versionMetadata`, `shared` (holds the owner's e-mail), `triggerCount`,
  `sourceWorkflowId`.
- **Ids that belong to one instance:** `nodes[].credentials.<type>.id`; the NocoDB base and table ids
  in the node parameters (`projectId.value`, `table.value`). The workflow id and node ids travel with
  the file.
- **Credentials are not matched by name.** A workflow imported with A's credential id cannot be
  activated on B (`Credential "nocodb" no longer exists`), although B has a credential of that name.
  With B's id written into the file it activates. So `apply` must fill the id from the name
  (`${connection:<name>}`, D-4a).
- **Activity is lost on every import**, also when the workflow was active before:
  the CLI says `Deactivating workflow`. `--activeState=fromJson` fails outside queue or multi-main
  mode. The API call activates without a restart. So `apply` reads the active names first and
  activates them again (D-7, workflow activity).
- **Kept:** nodes, connections, positions, `settings`, tags (created on B by the import), name.
- **Changing as files:** proven: an edited node position, a setting and an added tag are applied by a
  re-import over the existing workflow. Not tried: adding or removing nodes, renaming a workflow.
- **Removal:** the CLI removes nothing. Over the API, archive then delete; `DELETE` answers 409 while
  the workflow is still being unpublished and succeeds a little later.
- **Not carried:** credential values (by design). `pinData` and `staticData` are part of the export
  and are dropped by the tool (D-6).
- **Needs:** command access to the n8n container or host for `<cli>`, and an API key.

## Appsmith

### Commands

| Step | Call |
|---|---|
| sign in | `POST /api/v1/login` (form), with `X-Requested-By: Appsmith`, `Origin` and the `X-XSRF-TOKEN` cookie value |
| capture | `GET /api/v1/applications/export/{applicationId}` |
| load, first time | `POST /api/v1/applications/import/{workspaceId}` (multipart `file`) |
| load, again | the same with `?applicationId={id}`; without it a second application `equipment (1)` appears |
| publish | `POST /api/v1/applications/publish/{applicationId}`; an import publishes nothing |

### What was observed

- **The export carries secrets.** The REST data source's header values are exported as written,
  here the NocoDB API token (`datasourceList[].datasourceConfiguration.headers`). The tool must drop
  `datasourceConfiguration` (D-6 allow-list); the header name `xc-token` also matches D-6 rule 1.
- A file without `datasourceConfiguration` imports. The data sources are created on B by name with
  no URL and no headers; the person sets them once. A later import into the same application keeps
  what was set, although the answer still lists them as `unConfiguredDatasourceList`.
- Actions refer to their data source and page by name (`nocodb`, `Page1`), widgets keep their ids.
- Import into the existing application changes it in place: an edited action body was applied, and
  an action left out of the file was removed. So D-7's "equal to the files" holds for an application.
- **Volatile:** the published copies (`pageList[].publishedPage`, `actionList[].publishedAction`,
  `exportedApplication.publishedPages`), which appear only after publishing and may differ from the
  edit copy. `gitSyncId`, `updatedAt`, `createdAt` and `columnUpdatedAt` travelled unchanged.
- **Ids that belong to one instance:** the application id (not in the file), and the NocoDB table and
  view ids inside action paths and query parameters.
- **Changing as files:** proven for an action's body and for removing an action. Not tried: widgets
  and pages.
- **Git sync:** this edition offers it in part: `POST /api/v1/applications/ssh-keypair/{id}` answers
  201 with a key. Connecting a remote was not tried, since candidate 1 passed.
- **Not carried:** data source URLs and secrets (hand step), the workspace, users and permissions.

## NocoDB

Candidate 1: there is no export or import of a schema, so the tool reads the meta API and writes its
own file (`saved/nocodb/schema-a.json`; a raw table answer is `meta-get-table-loans.json`), then
recreates it call by call. Candidates 2 and 3 were not needed.

### Calls (header `xc-token`)

| Step | Call |
|---|---|
| list | `GET /api/v2/meta/bases/`, `GET /api/v2/meta/bases/{base}/tables` |
| read a table | `GET /api/v2/meta/tables/{id}` (columns, select options, link options), `.../{id}/views` |
| read a view | `GET /api/v2/meta/views/{id}/filters`, `.../sorts`, `.../columns` |
| create | `POST /api/v2/meta/bases/`, `.../bases/{base}/tables` (plain columns and options), `.../tables/{id}/columns` (links), `.../tables/{id}/grids` or `forms` |
| set a view | `POST .../views/{id}/filters`, `.../sorts`; `PATCH .../views/{id}/columns/{column}` (shown, order, width) |

### Checked one by one, A against an empty B

| Item | Equal |
|---|---|
| Tables, plain columns (type, display value, required, unique, default, description) | yes |
| Select field: option titles, colours, order | yes |
| Links: has-many with its belongs-to side, and many-to-many, both column titles | yes, when made as below |
| Grid views: filters, sorts, hidden column, column order and width | yes |
| Form view: columns shown and their order | yes |

### What was observed

- **Normalisation:** ids are not in the file (tables, columns and views are named);
  `meta.defaultViewColVisibility` reads `1` on A and `true` on B; system link columns carry a
  per-base prefix (`nc_<4 characters>___`), dropped from names.
- **Links need pairing and order.** One call makes both columns of a link and the platform names the
  back one (`Items`, `Items1`). Made in alphabetical order, the two back columns came out swapped. So
  the file records each link's other column, links are made in the column order of the file, and the
  back column is renamed to the recorded title.
- **Changing in place** (on B): proven for adding, renaming (id kept) and removing a column, adding a
  select option and removing a filter. Not tried: changing a column's type, removing or renaming a
  select option, removing a table or a link.
- **Ids that belong to one instance:** base, table, view and column ids; the other two platforms
  refer to the base, table and view ids.
- **Not tried, so not known to be kept:** form field labels and required settings, gallery, kanban and
  calendar views, grouping, row height, row colouring, view locks, webhooks, formula, lookup and
  rollup columns.
- **Not carried by design:** records, users, permissions, API tokens.
- **Needs:** an API token with access to the base.

## Wired together (task 1.6)

B's three containers were recreated empty, then loaded from A's captures. A browser check on B's
published page passed: `page reads rows: yes`, `loans before 1 after 2` after the button
(`saved/wired-b.png`). The new row came through B's n8n workflow into B's NocoDB.

**Order that works:** NocoDB schema (it gives the ids), two demo rows; n8n connection, then the
workflow with B's ids, then activate; Appsmith import with B's ids, data source settings, publish.

**Every place an id or address of A occurs in the captured files:**

| Value | Place | On B |
|---|---|---|
| NocoDB base id | workflow `nodes[].parameters.projectId.value` | rewritten |
| NocoDB table id | workflow `nodes[].parameters.table.value` | rewritten |
| NocoDB table id | application `actionList[].unpublishedAction` and `publishedAction`, `actionConfiguration.path` | rewritten |
| NocoDB view id | the same two, `actionConfiguration.queryParameters[].value` | rewritten |
| n8n credential id | workflow `nodes[].credentials.<type>.id` | rewritten |
| n8n workflow id | workflow `id`, `shared[].workflowId` | kept (`shared` is dropped as volatile) |
| n8n project id | workflow `shared[].projectId`, `shared[].project.id` | dropped with `shared` |
| Appsmith workspace and application ids | inside `gitSyncId` of data sources, pages and actions | kept, harmless |

**Addresses and secrets are in no captured file** once `datasourceConfiguration` is dropped. They
live in the Appsmith data sources (URL, `xc-token` header) and the n8n credential (host, token),
which were set on B by hand steps done over each API. Containers reach each other by service name
(`http://nocodb-b:8080`), the host by the published port, so the address a platform uses for another
is not the address the person opens: `platform.toml` needs the former for these settings.

**Recommendation (the lead decides):** continue. All three round-trip with candidate 1 and the wired
application works on an empty instance. The costs to carry: the id rewrites above (D-4a), the hand
step for data sources and connections, activity to restore in n8n, and the NocoDB items not tried.

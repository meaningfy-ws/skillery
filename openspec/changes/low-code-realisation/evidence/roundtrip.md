# Round-trip trial (D-5, DEC-4)

Run on 2026-12-24 on the disposable instances of `tests/platform/compose.yaml` (n8n 3.6.8, NocoDB
2026.12.0, Appsmith CE v2.8.3), with the fixture of `tests/platform/fixtures.py` on A. Fixture data
only. Raw responses kept for the adapter tests are under `saved/`.

## Result

| Platform | Candidate chosen (D-5) | Equal after capture A, load into empty B, capture B | Wired |
|---|---|---|---|
| n8n | 1: CLI `export:workflow` / `import:workflow`, with the public API for activity, credentials and removal | yes, after the normalisation below | task 1.6 |
| Appsmith | 1: the instance's HTTP export and import of an application, then publish | yes: the edit-mode content is identical once data source settings are dropped | task 1.6 |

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

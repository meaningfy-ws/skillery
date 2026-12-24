# Round-trip trial (D-5, DEC-4)

Run on 2026-12-24 on the disposable instances of `tests/platform/compose.yaml` (n8n 3.6.8, NocoDB
2026.12.0, Appsmith CE v2.8.3), with the fixture of `tests/platform/fixtures.py` on A. Fixture data
only. Raw responses kept for the adapter tests are under `saved/`.

## Result

| Platform | Candidate chosen (D-5) | Equal after capture A, load into empty B, capture B | Wired |
|---|---|---|---|
| n8n | 1: CLI `export:workflow` / `import:workflow`, with the public API for activity, credentials and removal | yes, after the normalisation below | task 1.6 |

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

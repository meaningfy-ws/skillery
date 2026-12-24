# n8n

Proven on n8n 3.6.8. State in git: `platform/n8n/workflows/<name>.json` and
`platform/n8n/active.json`.

## Mechanism

| Step | How |
|---|---|
| capture | `<cli> export:workflow --all --separate --output=<dir>`, then copy `<dir>` out |
| load | copy the files in, then `<cli> import:workflow --separate --input=<dir>` |
| activate | `POST /api/v1/workflows/{id}/activate` |
| list connections | `GET /api/v1/credentials` (name, type, id; no secret values) |
| remove a workflow | `POST /api/v1/workflows/{id}/archive`, then `DELETE /api/v1/workflows/{id}` |

It needs both command access to the n8n container or host (`cli` in `platform.toml`, for example
`docker exec <container> n8n`) and an API key.

## How it behaves

- An import keeps the workflow id, nodes, connections, positions, settings, tags and name. A second
  import of the same file changes nothing.
- **Every import deactivates the workflow**, also one that was active, so the active ones are
  activated again over the API. The CLI option `--activeState=fromJson` works only in queue or
  multi-main mode.
- **Connections are not matched by name.** A workflow holding another instance's connection id
  cannot be activated, so the id is filled from the connection's name. NocoDB base and table ids in
  node parameters are per instance too.
- The CLI removes nothing. `DELETE` answers 409 while the workflow is still being unpublished and
  succeeds a little later.
- The export carries `pinData` and `staticData`; both are dropped. Timestamps, version fields,
  `shared` (it holds the owner's e-mail), `triggerCount` and `sourceWorkflowId` are dropped too.

## Hand steps

On each new instance the person creates each connection in `platform/connections.md`, under the same
name, and supplies its secret. An address inside it is the one n8n uses to reach the other platform,
which may differ from the one the person opens.

## Changing it

| Change | Way |
|---|---|
| A node's position, a workflow setting, an added tag | edit the file and load |
| Adding or removing a node, renaming a workflow | not proven as a file edit: the person does it on screen, then capture |
| Any other edit to a workflow | not proven as a file edit: on screen, then capture |
| Removing a workflow | load, with the person's confirmation |

Not carried in git: connection secrets.

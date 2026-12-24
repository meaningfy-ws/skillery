# Appsmith

Proven on Appsmith CE v2.8.3. State in git: `platform/appsmith/<app>.json`, one file per
application.

## Mechanism

The instance's own export and import of an application over HTTP. Sign in first:
`POST /api/v1/login` (form) with the headers `X-Requested-By: Appsmith`, `Origin` and
`X-XSRF-TOKEN` (the value of the cookie of that name).

| Step | Call |
|---|---|
| capture | `GET /api/v1/applications/export/{applicationId}` |
| load, first time | `POST /api/v1/applications/import/{workspaceId}` (multipart `file`) |
| load, again | the same with `?applicationId={id}`; without it a second application appears |
| publish | `POST /api/v1/applications/publish/{applicationId}`; an import publishes nothing |

## How it behaves

- **The export carries secrets**: data source header values are written as they are. Every
  `datasourceConfiguration` is dropped before anything reaches the repository.
- An import into an existing application changes it in place, and what the file leaves out is
  removed.
- Actions name their data source and page; widgets keep their ids. NocoDB table and view ids inside
  action paths and query parameters are per instance.
- The published copies of pages and actions appear only after publishing and are dropped.

## Hand steps

On each new instance the person sets the URL and headers of each data source once: the import
creates it by name, empty. A later import into the same application keeps what was set, although
the answer still lists it as `unConfiguredDatasourceList`. The URL is the one Appsmith uses to reach
the other platform, which may differ from the one the person opens.

## Changing it

| Change | Way |
|---|---|
| An action's body, removing an action | edit the file and load |
| Widgets and pages | not proven as a file edit: the person changes them on screen, then capture |
| Any other edit to an application | not proven as a file edit: on screen, then capture |

Appsmith's Git sync is not used; this edition offers it only in part, and connecting a remote was not
tried.

Not carried in git: data source URLs and secrets, the workspace, users and permissions. Data typed
into a widget does travel in the application file and is not detected.

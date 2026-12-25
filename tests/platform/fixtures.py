"""Build the wired round-trip fixture on instance A, and an owner account with keys on A and B.

Stdlib only. Run once on freshly started instances (`compose.yaml`) with PLATFORM_SECRET set; the
passwords derive from it. Keys and ids go to PLATFORM_STATE (default: the temporary folder, mode
0600), never into the repository. Everything written to a platform is fixture data.
"""

import http.cookiejar
import json
import os
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

EMAIL = "fixture@example.org"
PORTS = {
    "a": {"appsmith": 18080, "nocodb": 18081, "n8n": 15678},
    "b": {"appsmith": 28080, "nocodb": 28081, "n8n": 25678},
}
STATE = Path(
    os.environ.get("PLATFORM_STATE", Path(tempfile.gettempdir()) / "platform-roundtrip-state.json")
)


REPOSITORY = Path(__file__).resolve().parents[2]


def password() -> str:
    secret = os.environ["PLATFORM_SECRET"]
    if len(secret) < 16:
        raise SystemExit("PLATFORM_SECRET needs at least 16 characters")
    return f"Pf1!{secret[:16]}"


def write_state(state: dict) -> None:
    """Keys and ids, to a new file only this user reads; never inside the repository."""
    if STATE.resolve().is_relative_to(REPOSITORY):
        raise SystemExit(f"PLATFORM_STATE must be outside the repository: {STATE}")
    STATE.unlink(
        missing_ok=True
    )  # an old file, or a link put there, keeps neither its mode nor its target
    with os.fdopen(os.open(STATE, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as handle:
        json.dump(state, handle, indent=2)


class Client:
    """One platform of one instance: JSON over HTTP with a cookie jar."""

    def __init__(self, instance: str, platform: str):
        self.url = f"http://127.0.0.1:{PORTS[instance][platform]}"
        self.headers: dict[str, str] = {}
        self.jar = http.cookiejar.CookieJar()
        # loopback only: an empty proxy table keeps passwords and tokens off a machine's http_proxy
        self.opener = urllib.request.build_opener(
            urllib.request.ProxyHandler({}), urllib.request.HTTPCookieProcessor(self.jar)
        )

    def call(self, method: str, path: str, body=None, *, form: bool = False, headers=None):
        data, sent = None, {**self.headers, **(headers or {})}
        for cookie in self.jar:
            if cookie.name == "XSRF-TOKEN":
                sent["X-XSRF-TOKEN"] = cookie.value
        if body is not None:
            data = (urllib.parse.urlencode(body) if form else json.dumps(body)).encode()
            sent["Content-Type"] = (
                "application/x-www-form-urlencoded" if form else "application/json"
            )
        request = urllib.request.Request(self.url + path, data=data, headers=sent, method=method)
        try:
            with self.opener.open(request, timeout=60) as response:
                raw = response.read()
        except urllib.error.HTTPError as error:
            raise RuntimeError(f"{method} {path}: {error.code} {error.read()[:400]!r}") from None
        try:
            return json.loads(raw) if raw else None
        except json.JSONDecodeError:
            return None


def nocodb_account(instance: str) -> tuple[Client, str]:
    client = Client(instance, "nocodb")
    session = client.call(
        "POST", "/api/v1/auth/user/signup", {"email": EMAIL, "password": password()}
    )
    client.headers["xc-auth"] = session["token"]
    return client, client.call("POST", "/api/v1/tokens", {"description": "roundtrip"})["token"]


def n8n_account(instance: str) -> tuple[Client, str]:
    client = Client(instance, "n8n")
    client.call(
        "POST",
        "/rest/owner/setup",
        {"email": EMAIL, "firstName": "Fixture", "lastName": "Owner", "password": password()},
    )
    scopes = client.call("GET", "/rest/api-keys/scopes")["data"]
    key = client.call(
        "POST", "/rest/api-keys", {"label": "roundtrip", "scopes": scopes, "expiresAt": None}
    )
    client.headers["X-N8N-API-KEY"] = key["data"]["rawApiKey"]
    return client, key["data"]["rawApiKey"]


def appsmith_account(instance: str) -> tuple[Client, str]:
    """Sign the super user up; return the client and the id of the default workspace."""
    client = Client(instance, "appsmith")
    client.headers.update({"X-Requested-By": "Appsmith", "Origin": client.url})
    deadline = time.monotonic() + 300
    while (
        True
    ):  # the container is healthy before its server answers; this call also sets the XSRF cookie
        try:
            client.call("GET", "/api/v1/users/me")
            break
        except (RuntimeError, OSError):
            if time.monotonic() > deadline:
                raise
            time.sleep(5)
    client.call(
        "POST",
        "/api/v1/users/super",
        {"email": EMAIL, "password": password(), "name": "Fixture"},
        form=True,
    )
    return client, client.call("GET", "/api/v1/workspaces/home")["data"][0]["id"]


def build_nocodb(client: Client) -> dict:
    """Two linked tables, a select field, a view with a filter and a sort, two items and one loan."""
    base = client.call("POST", "/api/v2/meta/bases/", {"title": "equipment"})["id"]
    tables = f"/api/v2/meta/bases/{base}/tables"
    options = [{"title": name} for name in ("laptop", "projector", "camera")]
    items = client.call(
        "POST",
        tables,
        {
            "title": "Items",
            "table_name": "items",
            "columns": [
                {"title": "Name", "column_name": "name", "uidt": "SingleLineText", "pv": True},
                {
                    "title": "Category",
                    "column_name": "category",
                    "uidt": "SingleSelect",
                    "colOptions": {"options": options},
                },
            ],
        },
    )["id"]
    loans = client.call(
        "POST",
        tables,
        {
            "title": "Loans",
            "table_name": "loans",
            "columns": [
                {
                    "title": "Borrower",
                    "column_name": "borrower",
                    "uidt": "SingleLineText",
                    "pv": True,
                },
            ],
        },
    )["id"]
    linked = client.call(
        "POST",
        f"/api/v2/meta/tables/{items}/columns",
        {"title": "Loans", "uidt": "Links", "parentId": items, "childId": loans, "type": "hm"},
    )
    link = next(c["id"] for c in linked["columns"] if c["title"] == "Loans")
    view = client.call("POST", f"/api/v2/meta/tables/{loans}/grids", {"title": "Open loans"})["id"]
    columns = client.call("GET", f"/api/v2/meta/tables/{loans}")["columns"]
    borrower = next(c["id"] for c in columns if c["title"] == "Borrower")
    client.call(
        "POST",
        f"/api/v2/meta/views/{view}/filters",
        {"fk_column_id": borrower, "comparison_op": "notblank", "logical_op": "and"},
    )
    client.call(
        "POST", f"/api/v2/meta/views/{view}/sorts", {"fk_column_id": borrower, "direction": "asc"}
    )
    item = client.call(
        "POST", f"/api/v2/tables/{items}/records", {"Name": "L-01", "Category": "laptop"}
    )
    client.call("POST", f"/api/v2/tables/{items}/records", {"Name": "C-01", "Category": "camera"})
    loan = client.call("POST", f"/api/v2/tables/{loans}/records", {"Borrower": "Ana Pop"})
    client.call(
        "POST", f"/api/v2/tables/{items}/links/{link}/records/{item['Id']}", [{"Id": loan["Id"]}]
    )
    return {"base": base, "items": items, "loans": loans, "view": view}


def build_n8n(client: Client, token: str, nocodb: dict) -> dict:
    """A webhook workflow that writes one loan through the NocoDB node; activated."""
    credential = client.call(
        "POST",
        "/api/v1/credentials",
        {
            "name": "nocodb",
            "type": "nocoDbApiToken",
            "data": {"apiToken": token, "host": "http://nocodb-a:8080"},
        },
    )["id"]
    workflow = client.call(
        "POST",
        "/api/v1/workflows",
        {
            "name": "record-loan",
            "nodes": [
                {
                    "name": "Webhook",
                    "type": "n8n-nodes-base.webhook",
                    "typeVersion": 2.1,
                    "position": [0, 0],
                    "webhookId": "record-loan",
                    "parameters": {
                        "httpMethod": "POST",
                        "path": "record-loan",
                        "responseMode": "lastNode",
                    },
                },
                {
                    "name": "NocoDB",
                    "type": "n8n-nodes-base.nocoDb",
                    "typeVersion": 4,
                    "position": [240, 0],
                    "credentials": {"nocoDbApiToken": {"id": credential, "name": "nocodb"}},
                    "parameters": {
                        "authentication": "nocoDbApiToken",
                        "resource": "row",
                        "operation": "create",
                        "projectId": {"__rl": True, "mode": "id", "value": nocodb["base"]},
                        "table": {"__rl": True, "mode": "id", "value": nocodb["loans"]},
                        "dataToSend": "mapWithFields",
                        "fieldsMapper": {
                            "mappingMode": "defineBelow",
                            "schema": [],
                            "value": {"Borrower": "={{ $json.body.borrower }}"},
                        },
                    },
                },
            ],
            "connections": {
                "Webhook": {"main": [[{"node": "NocoDB", "type": "main", "index": 0}]]}
            },
            "settings": {"executionOrder": "v1"},
        },
    )["id"]
    client.call("POST", f"/api/v1/workflows/{workflow}/activate", {})
    return {"workflow": workflow, "credential": credential}


def _widget(name: str, kind: str, row: int, **props) -> dict:
    return {
        "widgetName": name,
        "widgetId": name.lower(),
        "type": kind,
        "parentId": "0",
        "version": 1,
        "renderMode": "CANVAS",
        "isVisible": True,
        "isLoading": False,
        "parentColumnSpace": 10,
        "parentRowSpace": 10,
        "leftColumn": 2,
        "rightColumn": 62,
        "topRow": row,
        "bottomRow": row + 30,
        **props,
    }


def build_appsmith(client: Client, workspace: str, token: str, nocodb: dict) -> dict:
    """One page: a table on the NocoDB view and a button that calls the webhook."""
    plugin = next(
        p["id"]
        for p in client.call("GET", f"/api/v1/plugins?workspaceId={workspace}")["data"]
        if p["packageName"] == "restapi-plugin"
    )
    app = client.call(
        "POST", "/api/v1/applications", {"name": "equipment", "workspaceId": workspace}
    )["data"]
    page = app["pages"][0]["id"]

    def datasource(name: str, url: str, headers: list) -> dict:
        configuration = {"url": url, "headers": headers}
        created = client.call(
            "POST",
            "/api/v1/datasources",
            {
                "name": name,
                "workspaceId": workspace,
                "pluginId": plugin,
                "datasourceStorages": {
                    "unused_env": {
                        "environmentId": "unused_env",
                        "datasourceConfiguration": configuration,
                    }
                },
            },
        )["data"]
        return {"id": created["id"]}

    nocodb_source = datasource(
        "nocodb", "http://nocodb-a:8080", [{"key": "xc-token", "value": token}]
    )
    n8n_source = datasource("n8n", "http://n8n-a:5678", [])

    def action(name: str, source: dict, configuration: dict, behaviour: str) -> None:
        client.call(
            "POST",
            "/api/v1/actions",
            {
                "name": name,
                "pageId": page,
                "pluginId": plugin,
                "datasource": source,
                "runBehaviour": behaviour,
                "actionConfiguration": {"timeoutInMillisecond": 10000, **configuration},
            },
        )

    action(
        "getLoans",
        nocodb_source,
        {
            "httpMethod": "GET",
            "path": f"/api/v2/tables/{nocodb['loans']}/records",
            "queryParameters": [{"key": "viewId", "value": nocodb["view"]}],
        },
        "ON_PAGE_LOAD",
    )
    action(
        "recordLoan",
        n8n_source,
        {
            "httpMethod": "POST",
            "path": "/webhook/record-loan",
            "headers": [{"key": "content-type", "value": "application/json"}],
            "body": '{"borrower": "Button"}',
            "formData": {"apiContentType": "application/json"},
        },
        "MANUAL",
    )

    dsl = client.call("GET", f"/api/v1/pages/{page}?mode=EDIT")["data"]["layouts"][0]
    canvas = dsl["dsl"]
    canvas["children"] = [
        _widget(
            "Record",
            "BUTTON_WIDGET",
            2,
            text="Record a loan",
            buttonVariant="PRIMARY",
            onClick="{{recordLoan.run(() => getLoans.run())}}",
            dynamicTriggerPathList=[{"key": "onClick"}],
        )
        | {"rightColumn": 20, "bottomRow": 6},
        _widget(
            "Loans",
            "TABLE_WIDGET_V2",
            10,
            tableData="{{getLoans.data.list}}",
            dynamicBindingPathList=[{"key": "tableData"}],
            primaryColumns={},
            columnOrder=[],
        ),
    ]
    client.call(
        "PUT",
        f"/api/v1/layouts/{dsl['id']}/pages/{page}?applicationId={app['id']}",
        {"dsl": canvas},
    )
    client.call("POST", f"/api/v1/applications/publish/{app['id']}", {})
    return {"application": app["id"], "page": page, "workspace": workspace}


def main() -> None:
    state: dict = {}
    for instance in ("a", "b"):
        nocodb, nocodb_token = nocodb_account(instance)
        n8n, n8n_key = n8n_account(instance)
        appsmith, workspace = appsmith_account(instance)
        state[instance] = {"nocodb_token": nocodb_token, "n8n_key": n8n_key, "workspace": workspace}
        if instance == "a":
            state["a"]["nocodb"] = build_nocodb(nocodb)
            state["a"]["n8n"] = build_n8n(n8n, nocodb_token, state["a"]["nocodb"])
            state["a"]["appsmith"] = build_appsmith(
                appsmith, workspace, nocodb_token, state["a"]["nocodb"]
            )
    write_state(state)
    print(f"fixtures built on A; accounts on A and B; state in {STATE}")


if __name__ == "__main__":
    main()

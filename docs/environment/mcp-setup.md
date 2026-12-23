# MCP server setup (Claude Code)

The catalogue ships no MCP server configs: servers carry credentials and are
environment-specific. Install the ones you need **one by one**, locally, following the steps below
top to bottom for each server; copy a template and fill in your own paths and keys.

## Step 1 — Decide what you need

Install only what you use, from the ones this catalogue's skills/agents reference (generated from
[`dependencies.yaml`](../../dependencies.yaml)):

<!-- GENERATED:dependencies:mcp-setup -->
| Server | Why | Local package or hosted? |
|---|---|---|
| **GitNexus** | code intelligence; the impact check runs at planning, not at stage start or before the stage commit; the `implementer`/`code-reviewer` agents carry none | local (npm) |
| **Atlassian / Rovo** (Confluence, Jira) | ticket/doc lookups | hosted (Atlassian-run endpoint) |
| **Google Workspace** (Gmail, Drive, Calendar) | mail/doc/calendar lookups | hosted (OAuth) or CLI-native connector |
| **Odoo** | ERP data access | local (PyPI) |
| **Overleaf** | edit and compile a contract's LaTeX in its Overleaf project | local |
| **Neo4j** (per DB) | graph queries | local (`uvx`) |
| **MongoDB** | document-store queries | local (`npx`) |
| **Context7** (library docs) | live library documentation | local (`npx`) |
<!-- /GENERATED -->

## Step 2 — Open the config file

Claude Code reads the project `.mcp.json` (or user `~/.claude.json` / settings):
```json
{
  "mcpServers": {
    "<name>": { "command": "<cmd>", "args": ["..."], "env": { "SOME_TOKEN": "${SOME_TOKEN}" } },
    "<remote-name>": { "type": "http", "url": "https://example/mcp",
                        "headers": { "Authorization": "Bearer ${SOME_TOKEN}" } }
  }
}
```

Secrets: use environment variables (`${VAR}` placeholders) — never paste a literal token into the
file.

## Step 3 — Install the package (if any) and add its block

One sub-step per server from Step 1 — install first if it needs a local package, then add the
matching block to the file you opened in Step 2.

**3a. GitNexus** — install first:
```bash
npm install -g gitnexus            # or: npx gitnexus analyze  (bootstraps .gitnexus/run.cjs, no global install)
```
See [`AGENTS.md`](../../AGENTS.md) (GitNexus section) for the index/analyze commands this
project already conventions on. Then add:
```jsonc
"gitnexus": { "command": "node", "args": [".gitnexus/run.cjs", "mcp"] }
```

**3b. Atlassian** (Confluence / Jira, Rovo) — no local package; Atlassian hosts this endpoint, you
only need an API/OAuth token (or use Claude Code's built-in Atlassian connector instead of
self-configuring MCP):
```jsonc
"atlassian": { "type": "http", "url": "https://mcp.atlassian.com/v1/sse",
               "headers": { "Authorization": "Bearer ${ATLASSIAN_TOKEN}" } }
```

**3c. Google Workspace** (Gmail / Drive / Calendar) — no local package either; same shape as
Atlassian, or use Claude Code's built-in Google Workspace connector (Gmail, Drive, Calendar each
their own connector). Only self-configure the raw MCP server if you're pointing at your own gateway —
one server per product, or a combined gateway, following the provider's MCP endpoint + OAuth.
The endpoint URL and the OAuth token are not in this page: they are set per deployment by the operator of that computer.
```jsonc
"google-workspace": { "type": "http", "url": "https://<google-mcp-endpoint>/mcp",
                      "headers": { "Authorization": "Bearer ${GOOGLE_OAUTH_TOKEN}" } }
```

**3d. Odoo** (odoo-mcp-multi) — install first (PyPI:
[`odoo-mcp-multi`](https://pypi.org/project/odoo-mcp-multi/), multi-profile Odoo MCP server):
```bash
pip install odoo-mcp-multi
```
This provides the `odoo-mcp` console command used below. An Odoo profile is a named connection
(URL, database and credentials: user and password before Odoo 19, an API key from 19), which the tool
keeps in `~/.config/odoo-mcp/profiles.json` on macOS and Linux. Create yours in a terminal with
`odoo-mcp add-profile`, which asks for these and tests the connection. The URL, database name and account
are not in this page: they are set per deployment by the operator of that computer. `${ODOO_PROFILE}` is the
name you gave the profile. In `odoo-mcp-multi` 0.20.0, `odoo-mcp run` is the stdio server this block starts:
```jsonc
"odoo": { "command": "odoo-mcp", "args": ["run", "--profile", "${ODOO_PROFILE}"] }
```

**3e. Neo4j** (per database — repeat for each database):
```jsonc
"neo4j-<db>": { "command": "uvx", "args": ["mcp-neo4j-cypher", "--db", "<db>"],
                "env": { "NEO4J_URI": "${NEO4J_URI}", "NEO4J_PASSWORD": "${NEO4J_PASSWORD}" } }
```

**3f. MongoDB**:
```jsonc
"mongodb": { "command": "npx", "args": ["-y", "mongodb-mcp-server"],
             "env": { "MDB_MCP_CONNECTION_STRING": "${MDB_MCP_CONNECTION_STRING}" } }
```

**3g. Context7** (library docs):
```jsonc
"context7": { "command": "npx", "args": ["-y", "@upstash/context7-mcp"] }
```

## Step 4 — Verify

Restart Claude Code (it loads MCP config at startup), then ask the agent to list its available
tools/servers and confirm each one you added shows up. For a server needing a token, a failed auth
call (rather than "server not found") tells you the config loaded but the credential is wrong — a
useful distinction when troubleshooting.

> ⚠️ These templates are **illustrative defaults** — confirm the exact command/endpoint/auth against
> each tool's own current docs before use. Endpoints and package names change. They hold no real
> value: fill in your own paths and keys.

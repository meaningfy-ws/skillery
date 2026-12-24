# Export and import facts, searched 2026-12-24 (secondary, never groomed)

Read from search result summaries: check the exact wording at the source. "Not found" means not found
in this search. Task 1 of the PLAN proves each point on running instances.

| Platform | Found | Not found | Source |
|---|---|---|---|
| n8n | CLI `export:workflow --backup` writes one file per workflow; `import:workflow --separate` loads a folder; a decrypted credential export holds every secret in plain text | whether IDs and node links survive into an empty instance | https://docs.n8n.io/hosting/cli-commands/ , https://docs.n8n.io/deploy/host-n8n/keep-n8n-running/backup-and-restore |
| Appsmith | an application exports to JSON and imports from JSON or Git; data source secrets are not exported and are set by hand after import | a documented API for export and import; which editions include Git sync | https://docs.appsmith.com (import and export guides) |
| NocoDB | CSV, Excel and JSON import into a table (5 MB per file); import from Airtable | a native export of a whole base that imports back | https://nocodb.com/docs/product-docs/tables/create-table-via-import |

Earlier notes: `openspec/changes/archive/2026-12-24-development-styles/inputs/prior-art.md`.

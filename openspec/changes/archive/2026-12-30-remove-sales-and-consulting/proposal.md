# EPIC: Remove the bundles meaningfy-sales and meaningfy-consulting

**Parents:** `catalogue-governance`, UC-W7, UC-W8, UC-W14

This is the note of a breaking change, archived in the pull request that makes it. It overtakes issue
833 and goes into 6.0.0. The owner said yes to the removal on 2026-12-30.

## Why

Skillery is about building and development from now on (owner, 2026-12-29). Both plugins move to the
marketplace `vaultsmith`, with the same plugin, skill and agent names, from its release 0.4.0. Two copies
would drift apart, and a person with both would see each skill twice.

## What goes

1. `meaningfy-consulting`: `semantic-consulting-coach`, `decision-package`.
2. `meaningfy-sales`: `proposal-writing`, `estimation`, `sales-pipeline-custody`, `sales-accounts`,
   `sales-qualification`, `sales-conversations`, `sales-operations`; agents `proposal-writer`, `sales-agent`.
3. Their 25 trigger probes, evals, feature files and own tests, the guide of the sales agent, and the living specs
   `engagement-model`, `sales-method-ownership`, `sales-pipeline-custodianship` and `commercial-portfolio`
   (its rule that no skill states a package's prices moves to `catalogue-governance`).

Living specs that name a moved item are amended, not deleted: `user-documentation`, `workflow-definitions`,
`catalogue-governance`, `delivery-release-dod`, `build-lifecycle`, `executive-communication`, `test-strategy`
and smaller mentions. The two bundle pages keep their address and say what a user does.

## What a user does

0. Stop a scheduled sales run. It fails while the plugin is away. Start it again after step 5.
1. `claude plugin marketplace add meaningfy-ws/vaultsmith#main`, or, if it is there already,
   `claude plugin marketplace update vaultsmith`. Then **check that `vaultsmith` offers both plugins**
   (`claude plugin list --available --json`). If the command fails or one is missing, stop and uninstall nothing. An
   entry pinned to an older release updates without an error and still lacks them.
2. `claude plugin uninstall meaningfy-sales@meaningfy-skillery`
3. `claude plugin uninstall meaningfy-consulting@meaningfy-skillery`
4. `claude plugin install meaningfy-consulting@vaultsmith`
5. `claude plugin install meaningfy-sales@vaultsmith`

Sales requires consulting, hence the order. A person who has only consulting skips 2 and 5. Do not
prune `meaningfy-core` when the CLI offers it: both plugins need it. A plugin installed for a project needs
`--scope project` on 2 to 5; colleagues of that project need access to `vaultsmith` too. After 6.0.0 reaches a
computer, the old plugins show as failed to load until these steps are done. The sales agent's own configuration
is outside the plugins; no step touches it.

## Without access to vaultsmith

Its repository is private. Without access, a person loses the nine skills and two agents, with no replacement.
They can pin skillery to `v5.6.0` in Claude Code, which holds back all their skillery plugins. Claude Desktop reads
`develop` and cannot pin, so there the plugins go at the merge. The page makes no offer of access.

## What the remaining skills lose

- `executive-communication`, `guardrails`, `meaningfy-voice`, `skill-orchestration`, `test-strategy` and
  `writing-antipatterns` send the reader to moved skills. They keep the names, say once that the skill is in a
  plugin of `vaultsmith`, whose repository is private, offer no install, and go on. `epic-planning` starts the
  golden thread at the requirement specification instead. `live-conversation` only mentions a moved skill.
- Without the plugins, `executive-communication` and the reader's brief in `guardrails` have no criteria for an
  offer or a sales message. They use the message profile and say so.
- Navigator loses its built-in workflow `sales`: no sales phases, and it does not read the copy inside another
  marketplace's plugin. A repository file that says `"extends": "sales"` is reported and skipped, and the
  repository counts as strict. A repository can keep a complete copy in `docs/navigator/`.

## Decisions on what the moved plugins leave open

| Point | Decision | Reason |
|---|---|---|
| 15 external method skills in `dependencies.yaml` | stay, with pin and install command | The moved plugins need them: ten places send the reader to `skill-orchestration` for this help, four of them for a named skill. Without the entries the router has no install command |
| Their routing, `references/meaningfy-sales.md` and `meaningfy-consulting.md` | stays, without the two agents in column 2 | The same. The register gets an entry for each moved plugin with its skills, and three lint checks accept such a plugin where they asked for a bundle. Rows in `meaningfy-core.md` would need less code, but load with every core question |
| Rows `proposal` and `sales` and the two plugin names in `role-inventory.json` | stay | Navigator refuses to start an agent of an unlisted plugin without a named model, so `proposal-writer` would be refused |
| Checks CHK-90, 91, 94 to 98, 101, 104, 159 | stay, owner in `vaultsmith` | Six moved skills say that they answer this matrix. The rows name the skill, no longer a path; the offer profile (CHK-159) is no longer tested here |
| Use cases | UC-W7 to W10, W12 and W14 `missing`; W13 and W22 `partial` | They are the owner's goals and stay as records. W13 keeps the router, W22 `executive-communication` |
| `tests/test_no_package_facts.py` | stays for the remaining skills, without the parts that read moved files | No price belongs in a public skill |
| `test_generic_task_profiles.py`, `test_reader_criteria_text.py`, four owner tags | the entries on moved files go | Nothing left to read; the rest stays |
| Probes of remaining skills with a moved skill as near miss | stay | They test the remaining skill |
| Google Workspace and Odoo servers | stay | The moved plugins use them, and their setup is described here |
| Practice pages on sales and consulting, `roles-and-raci` | stay, with names for links to moved files | `vaultsmith` did not copy them; a moved file cites three practice pages |

## Risks

- **RISK-1** The merge reaches Claude Desktop at once. It waits for the owner's word. The five commands were tested
  on 2026-12-30 in an empty Claude Code configuration, from skillery 5.6.0 to `vaultsmith` 0.4.0, and all worked.
- **RISK-2** Plugins synced from claude.ai can keep the old copy beside the new one. The page says how to see it.
- **RISK-3** Pull request 1208 touches the same files. It merged first and is taken in here.

## Left out

- The practice pages on sales and consulting stay for now.
- A question for the owner: the future of the roadmap rows `add-commercial-chain`, `add-business-partners`,
  `add-advisory-agent` and `commercial-opponents`.
- Any edit of a moved file, their vault references included (issue 833).
- Navigator reading a workflow from another marketplace's plugin.

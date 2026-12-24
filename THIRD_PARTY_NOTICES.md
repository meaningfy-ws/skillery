# Third-Party Notices

This repository is licensed under Apache 2.0 (see `LICENSE`). Individual skills may
carry their own `LICENSE.txt`; where present, that license governs the skill.

## Referenced external skills and plugins

The Meaningfy skills and methodology **reference** (and depend on, but do not vendor)
the following external Claude Code skills/plugins. They are installed separately — see
[`docs/environment/setup.md`](docs/modules/ROOT/pages/environment/setup.adoc). Each remains under its own
license held by its respective owner:

| Component | Role here | Source |
|-----------|-----------|--------|
| `superpowers` 7.0.2 (MIT; `obra/superpowers`) | Source of the three wrappers `test-driven-development`, `systematic-debugging` and `verification-before-completion`, rewritten in our words and shipped in `meaningfy-core`; the plugin itself is optional, for contributors (`writing-skills`) | claude-plugins-official |
| `stream-coding` | Documentation-first delivery methodology | external skill |
| `commit-commands` | Commit / push / PR mechanics | claude-plugins-official |
| `code-review` | Read-only PR review command | claude-plugins-official |
| `gitnexus-*` | Code intelligence / impact analysis | external plugin |
| `context7` | Up-to-date library documentation (MCP) | external plugin |

No source code from these components is copied into this repository; Meaningfy skills
reference them by name. If attribution requirements change, update this file.

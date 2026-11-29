# opencode is retired

Skillery installs on Claude Code only. The opencode distribution was retired until further notice.

## What was removed

- the opencode installer and its tests, and the opencode catalogue;
- the agent map and the agent renderer;
- the opencode plugin that carried the hook checks;
- the `opencode-installer` CI job;
- the `opencode_*` fields of `dependencies.yaml`;
- the dual-CLI docs and specs;
- the opencode permissions that `vault-setup` wrote.

## Why

Skill development is lighter and faster when each change has one target. The owner retired
opencode until further notice: rule P-0008 supersedes P-0007, which asked for opencode to be kept
working.

## If you still use opencode

Pin the last release that carries it: `meaningfy-ws/skillery#v3.24.0`. That release will not
receive the later skills and fixes.

## Reviving it

A revival is an EPIC in `openspec/changes/`, not a direct pull request. It needs its own spec,
plan and gates.

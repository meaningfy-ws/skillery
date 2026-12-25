## ADDED Requirements

### Requirement: A legacy check stays importable from the lint module
A legacy check MAY live in any module of `tools/repo_lint/checks/`. Every name that
`tools.repo_lint.lint` offered before the move SHALL stay importable from it, and a test SHALL hold
those names (`own-code-repository-tools` DEC-4; design D-7).

#### Scenario: A legacy check moved to a module of checks
- **WHEN** a change moves a legacy check out of `tools/repo_lint/lint.py` and drops its name from that module
- **THEN** the name test fails and names the missing name

#### Scenario: A check module imported first
- **WHEN** a module of `tools/repo_lint/checks/` is imported in a fresh interpreter before `tools.repo_lint.lint`
- **THEN** the import succeeds

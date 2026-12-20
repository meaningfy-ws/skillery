## ADDED Requirements

### Requirement: The scaffold checks types strictly with one checker
A scaffolded Python repository SHALL run mypy in strict mode with the Pydantic plugin over its
package and its `tests/` folder through `make typecheck`, and SHALL print each type error as one
line. Test functions MAY stay unannotated. Pyright SHALL be configured only for the editor's
syntax, import and undefined-name diagnostics and SHALL give no type verdict. A fresh skeleton
SHALL pass `make check-all` under this configuration (strict-typing DEC-1, DEC-2, DEC-3).

#### Scenario: A function without annotations
- **WHEN** a package module defines `def total(lines): return sum(lines)` and the developer runs `make typecheck`
- **THEN** it fails, and mypy prints one error line naming the file, the line and `no-untyped-def`

#### Scenario: A type error in a test module
- **WHEN** a test passes an `int` where a `str` parameter is declared
- **THEN** `make typecheck` fails

#### Scenario: An unannotated test function
- **WHEN** a test function has no annotations and no other defect
- **THEN** `make typecheck` passes

#### Scenario: The editor gives no type verdict
- **WHEN** the editor diagnostics are read for a module holding a function without annotations
- **THEN** they report no type error

#### Scenario: A fresh skeleton
- **WHEN** a product or a library is scaffolded and the developer runs `make install` then `make check-all`
- **THEN** every check passes

### Requirement: The project's Checks block names the type check as a narrow check
The `AGENTS.md` template's Narrow checks row SHALL name the type check of the edited modules
(`uv run mypy <edited modules>`) beside the edited tests and lint (strict-typing DEC-4).

#### Scenario: A builder brief takes its narrow checks
- **WHEN** a lead copies the narrow checks of a freshly scaffolded repository into a brief
- **THEN** they include the type check of the edited modules

### Requirement: An existing repository adopts strict typing by ratchet
`project-setup`'s modernisation reference SHALL state that an existing repository adopts the
strict template by one override section that lists the modules not yet clean and relaxes the
strict flags one by one; a module SHALL leave the list in the change that makes it clean, and a
new module SHALL never be listed (strict-typing DEC-7).

#### Scenario: A listed module
- **WHEN** a module in the ratchet list holds a function without annotations
- **THEN** `make typecheck` passes

#### Scenario: A new module
- **WHEN** a module not in the list holds a function without annotations
- **THEN** `make typecheck` fails

## ADDED Requirements

### Requirement: A type-ignore comment names its code and a reason
A scaffolded project's Ruff selection SHALL flag a `# type: ignore` without an error code
(`PGH003`) and an `Any` in a function signature (`ANN401`). The rule
`mfy-suppression-without-reason` SHALL fail a `# type: ignore[<code>]` comment without a
` -- <reason>`, in any letter case, as it fails a `noqa` or `nosemgrep` comment (strict-typing
DEC-5).

#### Scenario: A blanket ignore
- **WHEN** a module line carries `# type: ignore`
- **THEN** `make lint` fails with `PGH003`

#### Scenario: An ignore with a code and no reason
- **WHEN** a module line carries `# type: ignore[arg-type]`
- **THEN** `make check-quality` fails, naming the line

#### Scenario: An ignore with a code and a reason
- **WHEN** a module line carries `# type: ignore[arg-type] -- legacy call, issue #9`
- **THEN** neither `make lint` nor `make check-semgrep` reports it

#### Scenario: Any in a signature
- **WHEN** a function declares a parameter of type `Any`
- **THEN** `make lint` fails with `ANN401`

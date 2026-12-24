## MODIFIED Requirements

### Requirement: Every ai-* domain has exactly one runbook and one DoD file
Each of the three `ai-*` domains SHALL contain exactly one runbook file and exactly one
Definition-of-Done file at its top level; the domains are `ai-coding/`, `ai-sales/` and
`ai-consulting/` under `docs/modules/ROOT/pages/practice/`. Neither a domain missing one of the two, nor a domain with
more than one runbook or more than one DoD file, SHALL exist.

#### Scenario: Every domain has exactly one runbook
- **WHEN** the top level of `ai-coding/`, `ai-sales/` and `ai-consulting/` under
  `docs/modules/ROOT/pages/practice/` is inspected
- **THEN** each contains exactly one file matching the domain's runbook (`build-lifecycle.adoc` +
  `openspec-runbook.adoc` together serve `ai-coding`'s operational-script role; `sales-runbook.adoc`
  for `ai-sales`; `advisory-runbook.adoc` for `ai-consulting`) and exactly one DoD file
  (`dod-quality-gates.adoc`, `sales-dod.adoc`, `consulting-dod.adoc` respectively)

#### Scenario: A domain with a missing DoD fails the check
- **WHEN** a domain directory under `docs/` is named as one of the three `ai-*` domains but has no
  file serving the DoD role
- **THEN** the domain fails this requirement until a DoD file, even a scaffold naming the gap rather
  than inventing criteria, is added

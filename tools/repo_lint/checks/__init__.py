"""The checks of the repository lint, one module per concern. A check has one of two result shapes:
a contract check is `(repo: Path) -> CheckResult` (design D-4) and is named in `registry.yaml`; a
legacy check is `(repo: Path) -> list[str]`, [] when clean, and is listed in `lint.ALL_CHECKS` or
`lint.ADVISORY_CHECKS`."""

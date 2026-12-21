# Scaffold probe (task 2.3, S6)

Run 2026-12-21 on feature/contracts-in-code after the Pin (task 2.2).

- `scripts/scaffold.sh -p orders -n "Orders" -a product --target $(mktemp -d)`: exit 0.
- `make install`: exit 0; `icontract==2.7.3` installed from the scaffolded `pyproject.toml`.
- `make check-all`: exit 0, once the probe repo had a `develop` branch with one commit. Without it
  `check-integrity` stops with "no merge base of HEAD and develop"; that is the probe's setup, not
  the template.

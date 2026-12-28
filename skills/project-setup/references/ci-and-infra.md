# CI and infra

## Private repositories: no tests on CI

**Hard rule.** In a private repository, on every trigger, GitHub Actions runs only:

- a deployment, with the build or publish step it needs (`terraform plan` on pull requests included);
- a very quick linter check, or something equally light.

Unit, integration, end-to-end, BDD and UI tests, coverage and other heavy jobs never run there. The
full gates (`make check-all`) run locally on the head commit before a merge. Public repositories
are outside this rule.

`scaffold.sh` writes the private CI unless it gets `--public`. For a repository that already has
workflows: `modernizing-existing-projects.md`, *CI of a private repository*.

## CI philosophy

CI is a light lint plus, on a public repository's pull requests, the job `artefacts`; the rest runs
locally.

- **CI** (`ci.yaml`, one `make` target a step, D12): `validate-spine`, `lint`, `check-bindings` on
  `install-lint`; with `--public`, on pull requests, `install-checks`, then `check-artefacts` (the
  `CHECKS` the artefact registry cites). No tests, builds or uploads.
- **Local**: everything else, with `make check-all`: `$(MAKE) -k -O -j$(JOBS) $(CHECKS)`, one
  target per check (`JOBS` defaults to the core count). Only `test` writes `coverage.xml`; a target
  that writes the same file (`coverage-report`) stays out of `CHECKS`, serial.
- **Pull request**: the body carries the result line of `make check-all`.

A `doc-only` repo gets a spec-check `ci.yaml` and a `docs.yaml` that only publishes to Pages
(default branch). `_reusable-tests.yml` stays opt-in, for public repositories only.

## The CD seam

Deploy is `ci-cd-delivery`'s. A deployable product gets a marked `deploy.yaml` TODO stub, never a
guessed workflow, until DevOps ratifies its §6; then render its templates and delete the stub. A
library or doc-only repo gets none. No secrets in the repo.

## Infra

`infra/` at the root (D11), multistage `docker/Dockerfile` (uv builder → slim non-root runtime).
Two gotchas: the dockerignore is `infra/docker/Dockerfile.dockerignore` (a nested Dockerfile
ignores a root one); `.env` is `infra/.env`, every Make docker target passes `--env-file
infra/.env`, and `make check-env` fails early with the fix. Committed: `infra/.env.example`, an
optional `infra/.env.common` (non-secret values), `.secrets.example`. Ignored by git and the
dockerignore: the real `infra/.env` and `.secrets`. Commit only what is safe in a public PR.

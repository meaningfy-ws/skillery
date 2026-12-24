> Derives from: the EPIC `documentation-restructure` in [`proposal.md`](proposal.md).

Written after delivery: one task per merged pull request, all merged into `develop` on 2026-12-23.
The size limits of a planned task were not applied. Gate results are the ones each pull request states.

## 1. Restructure

- [x] 1.1 Correct the false statements in guides and bundle descriptions (#916)
- [x] 1.2 Move developer pages into `docs/development/` · DEC-4 (#917)
- [x] 1.3 Generate one page per bundle and the chooser · D-1 · D-2 · DEC-2 (#918)
- [x] 1.4 Merge the runbook into the one setup page · DEC-1 (#926)
- [x] 1.5 Move user guides into bundle pages; add First use and Way of working · DEC-3 (#927)

## 2. Site

- [x] 2.1 Publish the docs to GitHub Pages per release · D-3 · D-4 · D-5 · DEC-5 · DEC-6 (#928)
- [x] 2.2 Add the site's landing page (#931)
- [x] 2.3 Pin `click` so that `make install` resolves (#937)

## 3. Cold reads

- [x] 3.1 Fix the first cold read's findings (#929)
- [x] 3.2 Say who sets the MCP and Odoo values · DEC-7 (#930)
- [x] 3.3 Fix the second cold read's findings (#932)
- [x] 3.4 Match the BDD order and the commit authority to their sources (#933)
- [x] 3.5 Fix the third cold read's findings and stop · DEC-8 (#936)

## Roadmap

- [x] 1.1 to 1.5, 2.1 to 2.3, 3.1 to 3.5

**Verification:** `make validate` and `make validate-spine`; release 5.1.0 published the site.

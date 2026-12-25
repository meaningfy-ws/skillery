#!/usr/bin/env bash
# A made-up catalogue and package document, with every field filled in.
set -euo pipefail
mkdir -p offers
cat > offers/catalogue.md <<'EOF'
# Offer catalogue

| Offer | Package | Where its document lives | Status |
|---|---|---|---|
| Example Offer | Example Package A | `offers/example-package-a.md` | active |
EOF
cat > offers/example-package-a.md <<'EOF'
# Package document: Example Package A

| Field | Entry |
|---|---|
| Offer name | Example Offer |
| Package name | Example Package A |
| Market and segment | public bodies with several departments |
| Who it addresses | the head of data |
| Problem it solves | departments use the same words for different things |
| Promise | the departments agree which definitions to share first |
| What is included | stage 1, Definitions Workshop, 2 sessions in 1 week: a list of agreed terms. Stage 2, Decision Note, 6 days: a written recommendation on what to do next. Not included: any implementation |
| Price and pricing basis | EUR 2,222, fixed price per package |
| Perks and guarantees | one follow-up call within 30 days |
| Terms | payment within 21 days of invoice; the offer is valid for 45 days |
| Proof | none yet |
| Status and review date | active, reviewed 2026-12-01 |
EOF

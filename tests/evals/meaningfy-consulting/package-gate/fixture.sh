#!/usr/bin/env bash
# A made-up catalogue and package document. The package names no decision deliverable.
set -euo pipefail
mkdir -p offers
cat > offers/catalogue.md <<'EOF'
# Offer catalogue

| Offer | Package | Where its document lives | Status |
|---|---|---|---|
| Example Offer | Example Package B | `offers/example-package-b.md` | active |
EOF
cat > offers/example-package-b.md <<'EOF'
# Package document: Example Package B

| Field | Entry |
|---|---|
| Offer name | Example Offer |
| Package name | Example Package B |
| Market and segment | logistics, mid-size companies |
| Who it addresses | the head of integration |
| Problem it solves | partners name the same things differently |
| Promise | the team knows where its partner interfaces disagree |
| What is included | one stage, Interface Review, 8 days: an interface inventory and a gap list. No recommendation and no decision document |
| Price and pricing basis | EUR 1,111, fixed price per package |
| Perks and guarantees | one repeat of the closing session |
| Terms | payment within 21 days of invoice |
| Proof | none yet |
| Status and review date | active, reviewed 2026-12-01 |
EOF

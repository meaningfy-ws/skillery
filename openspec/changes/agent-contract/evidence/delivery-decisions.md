# Delivery decisions: agent-contract

Kept here, not in `design.md`, which sits at the LARGE size budget (16,384 bytes).

- **D-10 (stage 1, by recommendation)** One builder ran tasks 1.1 to 1.4 in order, not one per task: they share `lint.py` and `agents.py` and each depends on the last. Undo: none needed.
- **D-11 (stage 1)** Task 1.1 skipped: `jsonschema` is already in `requirements-dev.txt` and `validate.yml` (landed by another EPIC), as 1.1 and DEC-6 allow.
- **D-12 (stage 1)** Task 1.4's fallback was not needed: the `lint-contract` legacy snapshot holds function names only. Two removed edge tests moved into `agent_frontmatter.yaml` as extra expects.
- **D-13 (stage 1)** A broken agent file is reported twice (`agent_frontmatter` and `agent_conformance`) until stage 2 removes the legacy parse; the design accepts it.
- **D-14 (stage 1)** No review run: small stage (112 added lines outside tests and docs, not the last stage, no recorded risk, security surface no). The verifier passed with no unmet item.
- DEC-2 to DEC-14 of `proposal.md` remain by recommendation and wait for the owner's validation.

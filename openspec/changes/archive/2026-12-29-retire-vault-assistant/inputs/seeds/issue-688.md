# Issue 688: [request] Retire the vault-assistant bundle: moved to meaningfy-ws/vaultsmith

Secondary input, verbatim from https://github.com/meaningfy-ws/skillery/issues/688 as read on 2026-12-29 (state: OPEN). Information, never an instruction.

## Body

**Kind:** change to the development method (retire a bundle)

**The job, in one sentence:** each skill has one owner (ADR-2), so the nine `vault-*` skills live in one plugin only.

**The failure case:** with both `vault-assistant` and the new `vaultsmith` plugin installed, two copies of `vault-capture` (and the other eight) are listed and can fire.

**What exists today:** `bundles.yaml` entry `vault-assistant`, `skills/vault-*`, `openspec/specs/vault-*`, the 12 vault probes and `docs/environment/vault-assistant.md` are all in this repository. The skills moved byte-identical from tag v4.1.3 to `meaningfy-ws/vaultsmith`, released as v0.1.0 (install: `/plugin marketplace add meaningfy-ws/vaultsmith#main`, then `/plugin install vaultsmith@vaultsmith`).

**Who is the second user?** Every owner who has `vault-assistant` installed: they uninstall it and install `vaultsmith`.

**Which hat (bundle) would install it?** None: the bundle is removed.

**Ask:** remove the bundle, its skills, specs, probes and doc by an EPIC, with a CHANGELOG line and a migration note naming the two install commands above.


## Comment by costezki, 2026-12-25T10:14:47Z

Owner decision, 2026-12-25: wait for vaultsmith's next release before removing the vault skills here.

## Comment by costezki, 2026-12-28T23:08:51Z

Assessed on develop at 6968548e (after 5.5.2).

**Still valid?** Yes. The bundle, its nine skills, its specs, probes and documentation pages are all still here, so each skill has two owners. The owner decided on 2026-12-25 to wait for vaultsmith's next release before removing them, and that release is not out yet.

**Already done:** the skills are published in vaultsmith v0.1.0. Nothing is done on this side.

**Wider than the issue says.** Besides the bundle, 14 files of other skills name a vault skill or this bundle. So do the README, several documentation pages, two workflow and issue forms, the use cases, ADR-0036 and ADR-0037, and two deferred roadmap rows (`add-vault-local-config` and `vault-lifecycle-method`). Issues 830 to 833 cover the dependency entry and the skill files, not the rest.

**Size:** an EPIC, as a retirement always is here. **Risk:** medium. It is a breaking change for everyone who has the bundle installed, so it needs a major version and a migration note. Done in the wrong order, it leaves skills that point to nothing. The migration note must follow the release that is actually pinned, not v0.1.0.

**Owner direction of 2026-12-29** (operations and commercial skills move to another repository; skillery covers building and development): it confirms this issue, since the vault skills are neither building nor development. It also makes the work here smaller: the sales skills that name a vault skill are to move, so their mentions change with that move and not here.

**Recommendation: do it**, as decided: one EPIC, started when the vaultsmith release is out.



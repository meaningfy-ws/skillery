---
name: meaningfy-voice
description: The Meaningfy voice profile, British English and no em dash, with its profiles for LinkedIn posts and blog articles. Trigger on "write a LinkedIn post for Meaningfy", "is this on-voice".
license: Apache 2.0
metadata:
  purpose: content
  area: cross-cutting
  subject: generic
  type: policy
  stage: any
  maturity: stable
---

# Meaningfy Voice

A foundation skill: it holds one resource and no method. The profile is the only place the
Meaningfy voice is stated; other skills cite it by name.

Read `references/company-voice.md` when a skill that writes for Meaningfy names this skill, or when a
text must be checked for voice: it holds the default voice for every produced artefact (wording and
tone, never structure), the SMILE values, the register rule that picks technical/educational,
executive or bind wording, before/after pairs and the quick checklist.

Read `references/channels/outreach-email.md` when writing a commercial email to a prospect, client
or partner: it adds what that channel changes (one ask, match the thread, what never goes in, the
sign-off).

Read `references/channels/linkedin.md` when writing a LinkedIn post: it adds the post review
profile (the tone is still the default profile).

Read `references/channels/blog.md` when writing a blog article: it adds the one difference from
the LinkedIn profile (the tone is still the default profile). Offer and internal message have no
channel profile yet: use the default profile.

External skills help here; `skill-orchestration` names them, when to use them and the Meaningfy rule that wins.

## Boundary & Related Skills

**Owns:** the company voice profile and the register selection rule.

**Does NOT own:** message structure (`executive-communication`), explanatory craft
(`explanatory-writing`), doc placement and form (`technical-writing`), or the genre-conditional
antipatterns (`writing-antipatterns`). Read `references/channels/linkedin.md` when you review a
post: it adds the *Review profile*; `references/channels/blog.md` when you review a blog piece: it
adds the difference. The adversarial reader's brief is `guardrails`'.

**Related:** `executive-communication`, `explanatory-writing`, `writing-antipatterns`, `vault-daily`, `sales-conversations` (applies the outreach-email channel).

Only the person can start `vault-daily`, so it is never among your available skills. If
`vault-conventions` is listed there, whichever plugin it comes from, `vault-daily` is installed too:
tell the person to type `/vault-daily`, and do not offer to install it.

If `vault-conventions` is not among your available skills, `vault-daily` is not installed: it ships
in the plugin `vaultsmith`, which needs `meaningfy-core` from the marketplace
`meaningfy-ws/skillery#releases`. Offer its install
(`/plugin marketplace add meaningfy-ws/vaultsmith#main`, then
`/plugin install vaultsmith@vaultsmith`); if the person declines or cannot reach the plugin, go on
without it and say what is lost: the morning note, which this skill does not write.

Answers `VAL, ROB, CLR` in `test-strategy`'s matrix (`references/generic-writing.md`).

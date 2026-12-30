# Acceptance: one-config-file

Date 2026-12-30.

Shown: `evidence/acceptance-report.md` in the close pull request #1194
(`docs: one-config-file acceptance report`), sections 5 and 6.

- Section 5, the demo on the merged code (`0f6ffad0e`): all four steps pass. An agent ran it; the owner
  has not run it.
- Section 6, the three measures: all pass. Settings files in the four sample repositories 8 to 3, in a
  new default product 2 to 0; style, tier and check levels the same before and after the move.

After the demo, #1195 corrected the integrity guard and made the move name the comments it leaves out.
The demo was not repeated; the full gates of the close pull request are recorded in its description.

Verdict: accepted under the owner's standing instruction, not by an answer to this report. The owner
said on 2026-12-19 "i want them impemened by the bot a-z", of the EPICs strict-typing, test-setup-lanes
and assurance-profile, and extended it on 2026-12-20 with "accept all" to the EPICs delivered after
them: a close pull request whose every criterion reads pass is taken as `accept <id>`.

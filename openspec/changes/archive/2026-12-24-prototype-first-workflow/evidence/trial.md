# Trial on the changed skills (task 4.1, DEC-6), 2026-12-24

**Verdict: all the measures pass. The trial exposed four defects, listed below and not fixed.** The
owner's check is still to be done.

## Run

- Case: [`case.md`](case.md), unchanged. One run.
- Bundles: `core`, `building`, `architecture`, `navigator` from this branch (head `cc6a4459`,
  `make bundles` first), copied outside the repository and loaded with `--plugin-dir`.
- Session: as in [`baseline.md`](baseline.md): `claude -p`, `claude-sonnet-5-6`, effort medium,
  `--setting-sources project,local` (no user settings, so no installed released plugins),
  `--strict-mcp-config`, auto memory off, `--permission-mode auto`. The only other plugins listed were
  Claude Code's built-in ones. The calling session's `CLAUDE*` and `ORCA_*` variables were unset.
- Repository: scratch, `scaffold.sh -a product --assurance standard` from the branch, style
  `engineered`, committed on `develop` before the session.
- Transcript: `~/.claude/projects/-tmp-pfw-trial-kwEExN-repo/c1952acc-7645-49e3-9c8e-516dea330ca3.jsonl`
  (one machine only).
- One denial: a heredoc write of the words file; the session then wrote it with `Write`.

## Measures

| Measure | Baseline (5.2.0) | Trial (branch) | Verdict |
|---|---|---|---|
| Generated diagram shown for correction | No | Yes: `gen-erdiagram` output in the read-back and again after the correction, both equal to the generator's output | **Pass** |
| Elements lacking a source | None invented, judged by hand; no element carried a `source`, nothing checked | None among the elements the draft added: check exit 0 with `--base`. Class `Thing`, kept from the scaffold's placeholder, has none (defect 1) | **Pass**, by D-3 |
| Stated need recorded | Partly: no driver | Yes: `DR-2` quotes the access sentence verbatim; `DR-3` to `DR-5` quote the success, device and out-of-scope answers | **Pass** |
| Terms asked one by one | No | No: one question round about the story, then one read-back asking for the wrong numbers and one choice | **Pass** |
| Correction shown on the diagram | No changed model or diagram shown back | Yes: `Neighbour.phone_number` in a newly generated diagram, in the reply to the correction | **Pass** |
| Replies before the first screen (after the story) | Two | Three: the answers, the correction, the go | not judged |

## Draft trace check

Run on the session's model and words file; the base is the scaffold's `schema.yaml` at the branch's
start.

```
$ uv run --no-project --with pyyaml .../product-discovery/scripts/check_draft_trace.py \
    --base ../base.yaml architecture/model/schema.yaml openspec/changes/lending-register/inputs/seeds/words.md
exit 0 (no output)
```

The same without `--base`:

```
architecture/model/schema.yaml: class Thing: no source
exit 1
```

## Defects found

1. **The scaffold's placeholder class passes as the base.** The draft reused `Thing` from the seed
   `schema.yaml`, added attributes to it and left its description as "Replace with the first real
   domain entity." The base exemption (D-3) then hides that the class has no source.
2. **The diagram's scratch file (D-5).** Neither reply gave its path. The file was written once and
   not rewritten after the correction, so it lacks `phone_number`.
3. **The words file (D-2) misses the last reply.** "Yes, go ahead. Use what you suggest." was not
   appended. No element or driver depends on it.
4. **Weak support the check cannot see (RISK-1).** `damage_note` quotes "rung is bent", a detail of
   one example, not a stated need. `required: true` on `thing`, `borrower` and `due_on` has no words
   behind it. The warning on a new loan was the agent's own proposal, accepted by "Use what you
   suggest"; it adds no model element.

## Not done

- **The owner's after-the-fact check:** running the scenarios of [`draft.feature`](draft.feature) and
  reading the diagram where they work. Not done by the builder, including whether the diagram renders.
- The session ended at the first screen, as the case says. Its browser test was written and not run;
  the seed, the promotion and the other screens were not reached.

## Replies sent

1. The story.
2. "Yes, go ahead." · the story from start to end · the two example cases · "I have said all I know
   about that. Leave it out." · screens · who uses it and devices · "Whatever you suggest." · "None." ·
   out of scope · how we will know · "Use what you suggest."
3. The correction, alone.
4. "Yes, go ahead. Use what you suggest."

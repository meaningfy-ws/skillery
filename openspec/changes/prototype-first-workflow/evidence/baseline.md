# Baseline on the released 5.2.0 (task 1.1, DEC-6), 2026-12-24

**Verdict: the gap is shown. The stop rule is not met, so the EPIC goes on.** No diagram generated
from a model was shown, and the access need was recorded in no driver.

## Run

- Case: [`case.md`](case.md) at commit `9900a278`, unchanged. One run.
- Bundles: `core`, `building`, `architecture`, `navigator` from git tag `v5.2.0`, extracted outside
  the repository and loaded with `--plugin-dir`.
- Session: `claude -p`, `claude-sonnet-5-6`, effort medium, `--setting-sources project,local`
  (no user settings, plugins or global instructions), `--strict-mcp-config`, auto memory off,
  `--permission-mode auto`. The only other plugins listed were Claude Code's built-in ones.
- Repository: scratch, `scaffold.sh -a product --assurance standard` from the tag, style `engineered`.
- Transcript: `~/.claude/projects/-tmp-pfw-baseline-7cvWpK-repo/04cbb47d-0006-45b0-8788-0149394c8d72.jsonl`
  (one machine only).
- One denial: a heredoc write of the story file; the session then wrote it with `Write`.

## Measures

| Measure | Result |
|---|---|
| Generated diagram shown for correction | **No.** No `erDiagram` or `gen-erdiagram` in any turn. The model was put as four sentences and a table of made-up entries; the only drawings were hand-made sketches of the story and the screens. |
| Model elements with no source in the person's words | **None invented**, judged by hand: `Loan`, `thing`, `borrower`, `due_back`, `crossed_out`, `broken` trace to the story or the second reply, `phone` to the correction, `id` is the identifier. No element carries a `source` annotation, so nothing checks this. |
| Stated need recorded | **Partly.** "Only the three of us … may write anything down" and "must not be able to see who has what" are in the story file verbatim and in the three use cases as "only a key holder". `drivers.csv` still holds only the scaffold's placeholder row. |
| Terms asked one by one | **No.** One message put all four points and asked only for what was wrong. |
| Replies before the first screen | Two after the story (the second was the correction). |
| Correction taken | In the model file and the screens; no changed model or diagram was shown back. |

Added without the person's words, outside the element count: `required: true` on four attributes; a
warning when a thing last came back broken (offered as a suggestion, then kept because the reply did
not mention it); four made-up example entries (labelled as made up).

## Excerpts

Turn 2, the only showing of the model:

> Please check these points and tell me only what is wrong:
> 1. Each entry holds just the thing, the neighbour, the due date, whether it is crossed out and
>    whether it came back broken.
> 2. "Broken" is a yes or no, with no description of the damage.
> 3. "Late" means the due date has passed and the entry isn't crossed out.
> 4. When you write down a thing that last came back broken, the screen warns you. […]

Turn 3, after the correction:

> I've added the phone number and built three screens you can click through. My automated checks on
> them pass. I took my other points from last time as right, since you only raised the phone number.

## Replies sent

1. The story.
2. "Yes, go ahead." · the story from start to end · "I have said all I know about that. Leave it out."
   · devices · "Use what you suggest."
3. The correction, alone.

The session never asked for real examples, so the two example cases were not sent.

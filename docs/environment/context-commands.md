# Context commands

The rules for when to reset or compact a session live in the `guardrails` skill, *Session hygiene*
([`skills/guardrails/SKILL.md`](../../skills/guardrails/SKILL.md)). This page only maps them to
Claude Code's commands. Checked against the official docs on 2026-11-08
([commands](https://code.claude.com/docs/en/commands),
[context window](https://code.claude.com/docs/en/context-window),
[prompt caching](https://code.claude.com/docs/en/prompt-caching),
[checkpointing](https://code.claude.com/docs/en/checkpointing)).

| Need | Claude Code |
|---|---|
| Fresh session | `/clear` (aliases `/reset`, `/new`); the old session stays resumable; `CLAUDE.md` is re-read |
| Compact, with a focus | `/compact <what to keep>` |
| Automatic compaction | at the context limit; tunable with `/autocompact <size>` or the `autoCompactWindow` setting |
| See the context size | `/context` |
| See the cost | `/usage` (alias `/cost`) |
| Go back to an earlier point | `/rewind` or Esc Esc (code, conversation or both; changes made through shell commands are not tracked) |
| Reopen a session | `/resume`, `claude --continue`, `claude --resume` |

**Prompt cache.** The cached prefix lives 5 minutes by default (API key, credits or a
cloud provider); on a subscription within plan usage the main conversation gets 1 hour. It is
invalidated by `/compact`, changing tools or connected servers, switching the model or the effort,
toggling fast mode, and a Claude Code upgrade. Editing `CLAUDE.md` mid-session does not invalidate
it, but the edit applies only after `/clear`, `/compact` or a restart.

Not documented at the time of checking: Claude Code's default auto-compaction threshold.

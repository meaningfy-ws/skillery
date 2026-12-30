# Owner seed, 2026-12-30 (secondary, never groomed)

The owner's words, verbatim, relayed by the coordinator of the session.

## First message

> by the way do we really need a separate file development-style.toml? why cant it live in the rpject.toml?

## The coordinator's answer, in summary

Low-code and documentation-only repositories have no `pyproject.toml`. The coordinator proposed to
write the file only when the style is not the default.

## Second message

> yes, write only when the development or quality style is not default, write it in pyproject by default, or skillery-conf.toml eitehr way is is fine we could wite there or there does not matter. So then any new cofig, we will write there.

## What the coordinator fixed for the planner

1. The development style and the assurance tier (the owner's "quality style") are written only when
   they differ from the default. Nothing written means the defaults.
2. Both live in one place, and every later skillery setting goes to the same place. The rule is
   stated where an author of a new setting will meet it.
3. The owner leaves the choice between `pyproject.toml` and `skillery-conf.toml` open. The
   coordinator chose `skillery-conf.toml` at the repository root, in every kind of repository, and
   asked the planner to attack the choice.
4. The planner asks the owner nothing: it decides by recommendation and logs each decision.

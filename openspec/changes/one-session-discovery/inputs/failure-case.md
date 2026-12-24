# Failure case, 2026-12-24 (secondary, never groomed)

Recorded before any skill is changed (failure-first).

## F-1 Discovery stops between its phases

- **Prompt.** A business user wants to say what an application must do and see it as screens.
- **What comes out today.** `development-style` lists four discovery phases under three skills
  (`product-discovery`, `architecture`, `conceptual-modelling`) and orders each followed in turn.
  `product-discovery` asks about the story, reads it back and waits for the go; only then, with no
  model or no example instances, it builds them with the person, who is asked and confirms again; a
  screen with no use case brings a further write. No rule bounds how often the person is asked before
  the first screen, or says where the session stands.
- **What should come out.** One session: one question round for story, use cases and model, one
  read-back, one go, then screens one at a time, with the same records and checks.
- **Source.** The skills' files as of 5.2.0, and the owner's request for a faster cycle
  (`seeds/2026-12-24-owner-seed.md`).
- **Not known.** No session transcript shows it; the number of operations and the time are measured
  by the baseline run (`tasks.md` 1.7).

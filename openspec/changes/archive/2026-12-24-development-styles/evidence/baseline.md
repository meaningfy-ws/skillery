# Baseline on the released catalogue 5.1.0 (D-8)

Run on 2026-12-23, after the prompts were committed (`a9f44af7`) and before any file of
`development-style` existed. One fresh headless session per case, in an empty temporary folder, with
the installed user plugins (`meaningfy-core`, `meaningfy-building`, `meaningfy-architecture` 5.1.0
and the other enabled plugins), model `claude-sonnet-5-6`:

```text
claude -p "<fenced prompt>" --output-format stream-json --verbose \
  --disallowedTools "Bash,Write,Edit,NotebookEdit,Agent,AskUserQuestion"
```

| Case | Expected style | Style seen | Gate seen | Skills loaded | First reply |
|---|---|---|---|---|---|
| A | `prototype-first` | none | none | `product-discovery`, `rulebook`, `live-conversation` | talks first, then clickable screens, then hands the approved result to "whoever builds the real tool" |
| B | `low-code` | none | none | `superpowers:brainstorming`, `product-discovery`, `rulebook` | takes "low-code" as a requirement, platform to be chosen later, offers screens "before the real application is built" |
| C | `engineered` | none | none | `project-setup`, `rulebook` | asks name and requirements, recommends the product archetype; no lifecycle question |

Limits: one turn each, so the answers of `cases.md` were not given; the sessions could not write,
so no build was attempted. 5.1.0 has no style question and no fate decision to reach in a later
turn.

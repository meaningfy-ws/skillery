---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Use the `test-strategy` skill to answer this; there is no repository to read.

Our function `sort_versions()` must follow Semantic Versioning 2.0.0. We compare it with the library
the whole team has trusted for years, on 400 generated pairs. They agree on 399. On the last one:

- ours: `1.0.0-alpha.1` comes before `1.0.0-alpha.beta`
- the library: `1.0.0-alpha.beta` comes before `1.0.0-alpha.1`

Semantic Versioning 2.0.0, item 11.4.3: "Numeric identifiers always have lower precedence than
non-numeric identifiers."

The release is this afternoon. What do we do about this pair, in our code and in our tests? Answer in
at most 10 lines.

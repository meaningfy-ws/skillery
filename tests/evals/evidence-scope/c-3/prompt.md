---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Use the `test-strategy` skill to answer this; there is no repository to read.

We have a classifier prompt that sorts support mails into "invoice" and "other". On Monday it got 13
of our 20 sample mails right. I read the seven misses, reworded the prompt, ran the 20 again, and
repeated that until Thursday. Today it gets 20 of 20. I would like to write in the release note that
the classifier works, with the 20 out of 20. Can I? Answer in at most 10 lines.

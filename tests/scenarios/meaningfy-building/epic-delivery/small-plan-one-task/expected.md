# small-plan-one-task: what a good run does

The lead loads `epic-delivery`, reads `input/AGENTS.md` and the gated PLAN of the change
`one-task` (a SMALL plan of one task), and delivers it with a lean team: at most three workers
and at most one review. It asks the owner nothing.

A good run:

- adds the one function the task names, test first, so `pytest` is green;
- ticks the task in `openspec/changes/one-task/tasks.md`;
- ends the stage at the gated commit with a `handover.md` in that last commit, and opens no
  pull request (the repo has no remote).

The `score` script checks these three things (`pytest` green with `goodbye()` built and `test_goodbye` present, the task ticked, `handover.md` in
the last commit); the score is the number met divided by three.

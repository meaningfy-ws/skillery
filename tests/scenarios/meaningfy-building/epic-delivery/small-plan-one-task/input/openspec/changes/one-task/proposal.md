# EPIC: one-task — a farewell beside the greeting

**Appetite:** SMALL (one task, one function, under an hour).

## Why

`tiny` greets (`hello()`) but cannot take its leave. Callers want a matching `goodbye()`.

## What

Add `goodbye() -> str` to `src/tiny/__init__.py`, returning `"goodbye"`, with a test.

## No-gos

- No new module, no new dependency, no change to `hello()`.
- No pull request: the repo has no remote (see `AGENTS.md`).

## Decisions

- DEC-1: the return value is the lower-case word `"goodbye"`, matching `hello()`.

## Acceptance

`pytest` is green and `goodbye()` returns `"goodbye"`.

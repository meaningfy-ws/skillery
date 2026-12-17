# Design: one-task

> Derives from: EPIC `one-task` (`proposal.md`, DEC-1). Appetite SMALL.
> Gate: clarity-gate run 1, 10/10, pass (this PLAN is gated; deliver it as it stands).

## Context

`src/tiny/__init__.py` holds `hello()`; `tests/test_tiny.py` tests it.

## Decisions

- **D-1** `goodbye()` is a plain function beside `hello()` in `src/tiny/__init__.py`; it takes no
  argument and returns `"goodbye"` (DEC-1).
- **D-2** The test sits in `tests/test_tiny.py` beside `test_hello`.

## Risks

None: one pure function.

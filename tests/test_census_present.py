"""`census.py` as it behaves today (`own-code-shipped-scripts` D-3), pinned before its cleaning.

The stale-claim check asks, for each dead holder, whether an agent works in that claim's own
worktree: the question carries the worktree of the claim it is asked for.
"""

from tests.test_branch_census import HOST, Claim, census, state, wt


def test_stale_claim_asks_about_each_dead_holder_with_its_own_worktree(monkeypatch):
    a, b = wt("a", "feature/a"), wt("b", "feature/b")
    s = state(["feature/a", "feature/b"], live=["a", "b"], worktrees=[b, a])
    s.dirty = {a.path: True, b.path: True}
    claims = {
        b.path: Claim(kind="stage", holder="two", pid=2, host=HOST, time=1000.0),
        a.path: Claim(kind="build", holder="one", pid=1, host=HOST, time=1000.0),
    }
    asked: list[tuple[str, str]] = []

    def at_work(claim, path) -> bool:
        asked.append((claim.holder, path))
        return path == b.path

    monkeypatch.setattr(census, "agent_at_work", at_work)
    found = census.classify(s, claims=claims, host=HOST, alive=lambda pid: False)
    assert asked == [("one", a.path), ("two", b.path)]
    assert [f.line() for f in found if f.code == "STALE-CLAIM"] == [
        f"STALE-CLAIM {a.path} build one is dead, tree is dirty"
    ]

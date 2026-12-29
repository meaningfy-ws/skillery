"""What the classifier takes from the environment; no other module reads it."""

import os

# Each of these would bill an account instead of the subscription.
PAID_PREFIXES = ("ANTHROPIC_", "CLAUDE_CODE_USE_")
PAID_KEY = "CLAUDE_CODE_API_KEY_FILE_DESCRIPTOR"


def child_environment() -> dict[str, str]:
    """The environment `claude` is started with: the caller's, without any other way to pay."""
    return {
        name: value
        for name, value in os.environ.items()
        if name != PAID_KEY and not name.startswith(PAID_PREFIXES)
    }

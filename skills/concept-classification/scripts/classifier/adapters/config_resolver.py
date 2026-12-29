"""What the classifier takes from the environment; no other module reads it."""

import os

# Of the variables of `claude` only its login: any other, a future one too, may bill an account.
OF_CLAUDE = ("ANTHROPIC", "CLAUDE")
LOGIN = ("CLAUDE_CONFIG_DIR", "CLAUDE_CODE_OAUTH_TOKEN")


def child_environment() -> dict[str, str]:
    """The environment `claude` is started with: the caller's, without any other way to pay."""
    return {
        name: value
        for name, value in os.environ.items()
        if name in LOGIN or not name.startswith(OF_CLAUDE)
    }

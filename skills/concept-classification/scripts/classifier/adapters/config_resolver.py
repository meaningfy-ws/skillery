"""What the classifier takes from the environment; no other module reads it."""

import os
from dataclasses import dataclass, field

from classifier.domain.types import ClassifierError

# Of the variables of `claude` only its login: any other, a future one too, may bill an account.
# Nor the key of a Langfuse server, which is for `upload` alone.
BARRED = ("ANTHROPIC", "CLAUDE", "LANGFUSE")
LOGIN = ("CLAUDE_CONFIG_DIR", "CLAUDE_CODE_OAUTH_TOKEN")
OF_LANGFUSE = ("LANGFUSE_BASE_URL", "LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY")


class MissingVariableError(ClassifierError):
    """A variable is not set, or empty; the message names it."""


@dataclass(frozen=True)
class Connection:
    """The Langfuse server and its keys; none is in the repr, as a URL too may hold a password."""

    base_url: str = field(repr=False)
    public_key: str = field(repr=False)
    secret_key: str = field(repr=False)


def langfuse_connection() -> Connection:
    values = [os.environ.get(name, "") for name in OF_LANGFUSE]
    missing = [name for name, value in zip(OF_LANGFUSE, values, strict=True) if not value.strip()]
    if missing:
        raise MissingVariableError(f"not set in the environment: {', '.join(missing)}")
    return Connection(*values)


def child_environment() -> dict[str, str]:
    """The environment `claude` is started with: the caller's, without what is barred."""
    return {
        name: value
        for name, value in os.environ.items()
        if name in LOGIN or not name.startswith(BARRED)
    }

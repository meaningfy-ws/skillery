"""The refusal every part of the scenario runner raises; a command prints it and exits 2."""


class RefusedError(Exception):
    """The command may not go on; the message says why."""


Refused = RefusedError

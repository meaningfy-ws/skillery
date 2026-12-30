"""How the refusal of a YAML file shows a value that does not fit."""

from pydantic_core import ErrorDetails

NOT_A_TEXT = "string_type"  # the type pydantic gives to a value that is no text


def refusal(details: ErrorDetails) -> str:
    """The message of pydantic; where a text was expected, with the value given."""
    message, given = details["msg"], details["input"]
    if details["type"] != NOT_A_TEXT:
        return message
    if isinstance(given, (dict, list)):
        return f"{message}, not {short(given)}"
    return f"{message}, not {given!r}: put it in quotes"  # YAML reads Yes as true, 1.0 as a number


def short(given: object) -> object:
    """A list or a mapping by its kind only: with nested aliases its text may be endless."""
    if isinstance(given, list):
        return "a list"
    return "a mapping" if isinstance(given, dict) else given

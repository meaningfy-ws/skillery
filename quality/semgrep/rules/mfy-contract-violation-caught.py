import icontract
from icontract import ViolationError


def bad_bare():
    # ruleid: mfy-contract-violation-caught
    try:
        run()
    except ViolationError:
        return None


def bad_dotted():
    # ruleid: mfy-contract-violation-caught
    try:
        run()
    except icontract.ViolationError as error:
        log(error)


def bad_tuple():
    # ruleid: mfy-contract-violation-caught
    try:
        run()
    except (ValueError, ViolationError):
        return None


def bad_tuple_first():
    # ruleid: mfy-contract-violation-caught
    try:
        run()
    except (ViolationError, ValueError, KeyError):
        return None


def good_other_error():
    # ok: mfy-contract-violation-caught
    try:
        run()
    except ValueError:
        return None


def good_no_catch():
    # ok: mfy-contract-violation-caught
    raise ViolationError("a contract is a bug, never a flow")

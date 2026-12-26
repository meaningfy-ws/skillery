"""What artefact_checks.py does today with the number of its arguments (D-3).

`test_artefact_checks` starts the script as a child process for its exit codes, which coverage does
not see, so `main` is run here in this process.
"""

import pytest
import test_artefact_checks as lane_tests

USAGE = "artefact-checks: usage: artefact_checks.py REGISTRY TIERS TARGET...\n"


@pytest.mark.parametrize("argv", [[], ["artefacts.csv"]], ids=["none", "registry-only"])
def test_fewer_than_two_arguments_print_the_usage_and_exit_2(capsys, argv):
    code = lane_tests.artefact_checks.main(argv)

    said = capsys.readouterr()
    assert (code, said.out, said.err) == (2, "", USAGE)


def test_two_arguments_and_no_target_make_an_empty_list(tmp_path, capsys):
    registry = lane_tests.write_registry(tmp_path, [next(iter(lane_tests.IDS.values()))])

    code = lane_tests.artefact_checks.main([str(registry), str(lane_tests.TIERS)])

    said = capsys.readouterr()
    assert (code, said.out, said.err) == (0, "", "")


def test_a_cited_target_is_printed(tmp_path, capsys):
    target, identifier = next(iter(lane_tests.IDS.items()))
    registry = lane_tests.write_registry(tmp_path, [identifier])

    code = lane_tests.artefact_checks.main([str(registry), str(lane_tests.TIERS), target, "other"])

    said = capsys.readouterr()
    assert (code, said.out, said.err) == (0, f"{target}\n", "")

"""Every shipped framework, run on the invented fixture with its own scripted answers."""

import sys
from collections import defaultdict
from pathlib import Path
from typing import get_args

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.adapters.framework_files import load_frameworks, shipped_ids
from classifier.adapters.linkml_reader import read_model
from classifier.adapters.run_record import RunRecord
from classifier.domain.results import Band, ResultLine
from classifier.entrypoints import cli

FIX = Path(__file__).resolve().parent / "fixtures" / "concept_classification"
MODEL = FIX / "model"
BANDS = set(get_args(Band))


def _results(out: Path, framework_id: str) -> list[ResultLine]:
    """The results of a run in the mode `tree`, one for every class of the model."""
    answers = FIX / f"answers-{framework_id}-tree.yaml"
    command = ["run", str(MODEL), "--framework", framework_id, "--mode", "tree"]
    assert cli.main([*command, "--answers", str(answers), "--out", str(out)]) == 0
    lines = RunRecord(out).read_results()
    asked = [context.label for context in read_model([MODEL]).classes]
    assert sorted(line.label for line in lines) == sorted(asked)
    return lines


@pytest.mark.parametrize("framework_id", ["d3", "ufo-ontouml", "rea", "gist"])
def test_every_class_gets_a_best_category_and_a_band(tmp_path, framework_id):
    """Scenario: Each shipped framework gives a result."""
    lines = _results(tmp_path / "out", framework_id)
    [framework] = load_frameworks([framework_id])
    assert {line.best for line in lines} <= {category.id for category in framework.categories}
    assert {line.band for line in lines} <= BANDS


def test_every_class_gets_a_best_value_and_a_band_for_each_ontoclean_tag(tmp_path):
    """Scenario: Each shipped framework gives a result."""
    lines = _results(tmp_path / "out", "ontoclean")
    [framework] = load_frameworks(["ontoclean"])
    values = {tag.id: tag.values for tag_set in framework.tag_sets for tag in tag_set.tags}
    assert len(values) == 4
    for line in lines:
        assert line.best is None
        assert line.tags.keys() == values.keys()
        assert all(tag.best in values[tag_id] for tag_id, tag in line.tags.items())
        assert {tag.band for tag in line.tags.values()} <= BANDS


def test_no_two_frameworks_share_a_question_or_tag_id():
    """A file of answers holds one answer per class and id, for every framework of a run."""
    owners = defaultdict(list)
    for framework in load_frameworks(shipped_ids()):
        for node in (*framework.questions, *framework.tags):
            owners[node.id].append(framework.id)
    assert {name: ids for name, ids in owners.items() if len(ids) > 1} == {}

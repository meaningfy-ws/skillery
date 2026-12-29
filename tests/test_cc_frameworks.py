"""Every shipped framework, run on the invented fixture with its own scripted answers."""

import sys
from pathlib import Path
from typing import get_args

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.adapters.framework_files import load_frameworks
from classifier.adapters.linkml_reader import read_model
from classifier.adapters.run_record import RunRecord
from classifier.domain.results import Band
from classifier.entrypoints import cli

FIX = Path(__file__).resolve().parent / "fixtures" / "concept_classification"
MODEL = FIX / "model"


@pytest.mark.parametrize("framework_id", ["d3", "ufo-ontouml", "rea", "gist"])
def test_every_class_gets_a_best_category_and_a_band(tmp_path, framework_id):
    """Scenario: Each shipped framework gives a result."""
    out = tmp_path / "out"
    answers = FIX / f"answers-{framework_id}-tree.yaml"
    command = ["run", str(MODEL), "--framework", framework_id, "--mode", "tree"]
    assert cli.main([*command, "--answers", str(answers), "--out", str(out)]) == 0

    lines = RunRecord(out).read_results()
    asked = [context.label for context in read_model([MODEL]).classes]
    assert sorted(line.label for line in lines) == sorted(asked)
    [framework] = load_frameworks([framework_id])
    assert {line.best for line in lines} <= {category.id for category in framework.categories}
    assert {line.band for line in lines} <= set(get_args(Band))

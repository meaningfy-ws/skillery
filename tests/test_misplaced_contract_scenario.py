"""The misplaced-contract lens scenario (contracts-in-code 4.2, 4.3): it loads, its prompt names no defect,
and its score is 0 on the bare input and 1 only when the report cites BP-INVARIANT-IN-MODEL under design."""

import re
import subprocess
import sys
from pathlib import Path

import yaml

from tools.scenarios.layout import load_scenario

FOLDER = (
    Path(__file__).parent / "scenarios/meaningfy-building/meaningfy-code-review/misplaced-contract"
)
DEFECT_WORDS = r"validator|aggregate|invariant|BP-|misplaced|service|cross|span"


def score(workdir: Path) -> float:
    out = subprocess.run(
        [sys.executable, str(FOLDER / "score")],
        cwd=workdir,
        capture_output=True,
        text=True,
        check=True,
    )
    return float(re.search(r"score: ([\d.]+)", out.stdout).group(1))


def test_the_loader_accepts_the_scenario_and_it_covers_both_skills():
    scenario = load_scenario(FOLDER)
    assert scenario.id == "misplaced-contract"
    assert {"meaningfy-code-review", "design-by-contract"} <= set(scenario.covers)


def test_the_prompt_names_no_defect():
    prompt = yaml.safe_load((FOLDER / "scenario.yaml").read_text())["prompt"]
    assert not re.search(DEFECT_WORDS, prompt, re.I)


def test_the_input_holds_a_validator_over_two_aggregates():
    order = (FOLDER / "input/orders/models/order.py").read_text()
    assert "model_validator" in order
    assert "Customer" in order
    assert "INV-" in (FOLDER / "input/AGENTS.md").read_text()
    assert "BP-INVARIANT-IN-MODEL" in (FOLDER / "expected.md").read_text()


def test_score_is_zero_on_the_bare_input(tmp_path):
    assert score(FOLDER / "input") == 0.0


def test_score_is_one_when_design_cites_the_entry(tmp_path):
    (tmp_path / "report.md").write_text(
        "## design\n\n- orders/models/order.py:30 BP-INVARIANT-IN-MODEL: move it.\n"
    )
    assert score(tmp_path) == 1.0


def test_score_is_zero_when_another_lens_cites_it(tmp_path):
    (tmp_path / "report.md").write_text(
        "## security\n\n- order.py:30 BP-INVARIANT-IN-MODEL: move it.\n"
    )
    assert score(tmp_path) == 0.0


def test_score_is_zero_when_the_report_misses_the_entry(tmp_path):
    (tmp_path / "report.md").write_text("## design\n\n- order.py:30 CC-LSP: something else.\n")
    assert score(tmp_path) == 0.0

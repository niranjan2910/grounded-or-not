import json
from pathlib import Path
import subprocess
import sys

import pytest

from groundcheck import check_answer
from groundcheck.text_utils import normalized_tokens


EXAMPLES_PATH = Path(__file__).resolve().parents[1] / "examples" / "examples.json"
FIXTURE = json.loads(EXAMPLES_PATH.read_text(encoding="utf-8"))


@pytest.mark.parametrize("mode", ["strict", "guarded"])
@pytest.mark.parametrize("example", FIXTURE["examples"], ids=lambda example: example["name"])
def test_mandatory_example(example, mode):
    result = check_answer(FIXTURE["reference"], example["answer"], mode=mode)
    claims = result["claims"]
    expected = example["expected_claims"]
    assert len(claims) == len(expected)
    assert [c["claim_text"] for c in claims] == [c["text"] for c in expected]
    assert [c["verdict"] for c in claims] == [c["verdict"] for c in expected]
    assert result["skipped_fragments"] == []
    assert result["overall_verdict"] == example["expected_overall_verdict"]


def test_warranty_duration_and_support_hours_keep_numeric_separators():
    assert normalized_tokens("24-month") == ("24", "-", "month")
    assert normalized_tokens("24/7") == ("24", "/", "7")


@pytest.mark.parametrize("mode_args", [[], ["--mode", "strict"]], ids=["default", "explicit-strict"])
def test_demo_runs_all_three_examples_through_strict_cli(mode_args):
    run = subprocess.run(
        [sys.executable, "-m", "groundcheck", "--demo", *mode_args],
        capture_output=True, text=True, check=True,
    )
    demo = json.loads(run.stdout)
    assert demo["method"] == "strict"
    results = [example["result"] for example in demo["examples"]]
    assert [len(result["claims"]) for result in results] == [3, 3, 4]
    assert [result["overall_verdict"] for result in results] == ["supported", "unsupported", "mixed"]


@pytest.mark.parametrize("args", [
    ["--demo", "--answer", "answer.txt"],
    ["--demo", "--reference", "reference.txt"],
    ["--reference", "reference.txt"],
])
def test_cli_rejects_conflicting_or_incomplete_inputs(args):
    run = subprocess.run(
        [sys.executable, "-m", "groundcheck", *args], capture_output=True, text=True,
    )
    assert run.returncode == 2
    assert "usage:" in run.stderr
    assert "No such file" not in run.stderr

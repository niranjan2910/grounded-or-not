import json

import pytest

from evaluate import CASES_PATH, Counts, confusion_matrix, format_rate, load_cases
from groundcheck import check_answer, verify_claim
from groundcheck.text_utils import extract_claims


def test_metrics_with_distinct_denominators():
    pairs = (
        [("supported", "supported")] * 2
        + [("unsupported", "supported")] * 3
        + [("unsupported", "unsupported")] * 4
        + [("supported", "unsupported")]
    )
    counts = confusion_matrix(pairs)
    assert counts == Counts(tp=2, fp=3, tn=4, fn=1)
    assert counts.total == 10
    assert counts.rates() == {
        "Escape": (3, 7), "Supported recall": (2, 3),
        "Supported precision": (2, 5), "Accuracy": (6, 10),
    }
    assert [format_rate(*rate) for rate in counts.rates().values()] == [
        "3/7 (42.9%)", "2/3 (66.7%)", "2/5 (40.0%)", "6/10 (60.0%)"
    ]


def test_empty_and_single_class_metrics():
    empty = confusion_matrix([])
    assert empty.total == 0
    assert all(format_rate(*rate) == "0/0 (N/A)" for rate in empty.rates().values())
    misses = confusion_matrix([("supported", "unsupported")]).rates()
    assert format_rate(*misses["Escape"]) == "0/0 (N/A)"
    assert format_rate(*misses["Supported precision"]) == "0/0 (N/A)"
    assert format_rate(*misses["Supported recall"]) == "0/1 (0.0%)"


def test_invalid_verdict_cannot_disappear_from_metrics():
    with pytest.raises(ValueError):
        confusion_matrix([("supported", "no_claims")])


def test_duplicate_fixture_id_reports_line(tmp_path):
    row = json.dumps(load_cases(CASES_PATH)[0])
    path = tmp_path / "duplicate.jsonl"
    path.write_text(f"{row}\n{row}\n", encoding="utf-8")
    with pytest.raises(ValueError, match="line 2: duplicate ID"):
        load_cases(path)


def test_fixtures_have_single_claim_boundaries_and_separate_policy_texts():
    # Extraction is checked separately from the pre-segmented verifier metrics.
    cases = load_cases(CASES_PATH)
    for case in cases:
        claims, skipped = extract_claims(case["claim"])
        assert [c.text for c in claims] == [case["claim"]], case["id"]
        assert not skipped, case["id"]
    dev_refs = {c["reference"] for c in cases if c["split"] == "dev"}
    heldout_refs = {c["reference"] for c in cases if c["split"] == "heldout"}
    assert dev_refs and heldout_refs and dev_refs.isdisjoint(heldout_refs)


def test_evaluation_uses_verifier_without_answer_extraction(monkeypatch):
    text = "Cards expire in 30 days."
    expected = check_answer(text, text, mode="guarded")["claims"][0]

    def forbidden_extraction(_):
        pytest.fail("Pre-segmented verifier input should bypass extraction.")

    monkeypatch.setattr("groundcheck.checker.extract_claims", forbidden_extraction)
    assert verify_claim(text, text, mode="guarded") == expected

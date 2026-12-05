import sys
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from groundcheck import check_answer, verify_claim
from groundcheck import nli
from groundcheck.hybrid import entails


YES = {"entailment": 0.99, "neutral": 0.009, "contradiction": 0.001}
NEUTRAL = {"entailment": 0.01, "neutral": 0.98, "contradiction": 0.01}


def hybrid(ref, claim, scorer, **opts):
    return verify_claim(ref, claim, mode="hybrid", scorer=scorer, **opts)


def test_exact_and_questions_bypass_inference():
    score = Mock(side_effect=AssertionError("unexpected inference"))
    ref = "Can I send it back? A: You can return it."
    exact = hybrid(ref, "You can return it.", score)
    assert (exact["verdict"], exact["evidence_id"], exact["verdict_source"]) == ("supported", "E2", "deterministic")
    assert exact["nli_calls"] == 0 and exact["forward_scores"] is None
    missing = hybrid("Are returns free?", "Returns are free.", score)
    assert missing["reason_code"] == "no_eligible_evidence"
    score.assert_not_called()


@pytest.mark.parametrize("ref,claim,rule", [
    ("Refunds take 30 days.", "Money arrives in 60 days.", "r3_numbers_units"),
    ("Pay in 4 days.", "Pay in 4 weeks.", "r3_numbers_units"),
    ("Returns are not free.", "Returns are free.", "r4_negation"),
    ("Repairs may take weeks.", "Repairs take weeks.", "r5_qualifications"),
    ("Some repairs qualify.", "All repairs qualify.", "r5_qualifications"),
    ("Claims usually succeed.", "Claims succeed.", "r5_qualifications"),
    ("Access is free only when accompanied.", "Access is free.", "r6_conditions"),
    ("The courier pays the merchant.", "The merchant pays the courier.", "same_token_order"),
])
def test_factual_veto(ref, claim, rule):
    score = Mock()
    row = hybrid(ref, claim, score)
    assert (row["verdict"], row["reason_code"], row["rule_outcomes"][rule]) == ("unsupported", "factual_veto", "fail")
    score.assert_not_called()


@pytest.mark.parametrize("strategy,reverse,predicted", [
    ("forward", NEUTRAL, "supported"), ("bidirectional", YES, "supported"),
    ("bidirectional", NEUTRAL, "unsupported"),
])
def test_paraphrase_direction_and_scores(strategy, reverse, predicted):
    ref, claim = "Refunds can be given within 30 days.", "You can get back your money within 30 days."
    score = Mock(side_effect=[YES, reverse])
    row = hybrid(ref, claim, score, strategy=strategy, threshold=0.99)
    assert row["lexical_diagnostics"] == {"r1_complete_coverage": "fail", "r2_ordered_tokens": "fail"}
    assert (row["verdict"], row["verdict_source"], row["threshold"]) == (predicted, "nli", 0.99)
    assert row["model_revision"] == nli.REVISION and row["model_id"] == nli.MODEL
    expected_pairs = [(ref, claim)] if strategy == "forward" else [(ref, claim), (claim, ref)]
    assert [call.args for call in score.call_args_list] == expected_pairs
    assert row["nli_calls"] == len(expected_pairs)
    assert row["forward_scores"] == YES
    assert row["reverse_scores"] == (None if strategy == "forward" else reverse)


def test_threshold_is_inclusive_and_argmax_must_be_unique():
    assert entails(YES, 0.99)
    assert not entails(YES, 0.990001)
    assert not entails(NEUTRAL, 0)
    assert not entails({"entailment": 0.5, "neutral": 0.5, "contradiction": 0.0}, 0.5)


def test_all_passages_including_zero_overlap_compete_individually():
    ref = "Help costs 4 dollars. Is help free? Help requires payment. A: Assistance is complimentary."
    score = Mock(side_effect=[NEUTRAL, YES])
    row = hybrid(ref, "Free help.", score, strategy="forward")
    assert [(call.args) for call in score.call_args_list] == [
        ("Help requires payment.", "Free help."), ("Assistance is complimentary.", "Free help.")
    ]
    assert (row["coverage"], row["evidence_id"], row["verdict"]) == (0, "E4", "supported")
    assert row["evidence_text"] == "A: Assistance is complimentary."


def test_scored_multi_claim_answer_and_validation():
    result = check_answer("Returns cost nothing.", "Returns cost nothing. Returns are free.",
                          mode="hybrid", strategy="forward", scorer=Mock(return_value=NEUTRAL))
    assert result["overall_verdict"] == "mixed"
    assert [r["verdict_source"] for r in result["claims"]] == ["deterministic", "nli"]
    for opts in ({"strategy": "both"}, {"threshold": 1.1}, {"threshold": float("nan")}):
        with pytest.raises(ValueError):
            check_answer("Reference.", "", mode="hybrid", **opts)


def test_missing_dependency_is_actionable(monkeypatch):
    monkeypatch.setitem(sys.modules, "torch", None)
    with pytest.raises(nli.NLIUnavailable, match="requirements-nli.txt"):
        nli.LocalNLI()


def test_missing_and_broken_snapshot(monkeypatch, tmp_path):
    monkeypatch.setattr(nli, "CACHE", tmp_path)
    monkeypatch.setitem(sys.modules, "torch", SimpleNamespace(set_num_threads=Mock()))
    factory = Mock(side_effect=OSError("unreadable weights"))
    monkeypatch.setitem(sys.modules, "sentence_transformers", SimpleNamespace(CrossEncoder=factory))
    with pytest.raises(nli.NLIUnavailable, match="nli_smoke.py"):
        nli.LocalNLI()
    folder = tmp_path / nli.REVISION
    folder.mkdir()
    for name in nli.FILES:
        (folder / name).touch()
    with pytest.raises(nli.NLIUnavailable, match="Cannot load pinned"):
        nli.LocalNLI()
    assert factory.call_args.kwargs["local_files_only"] is True


def test_real_scorer_factory_is_lazy_and_reused(monkeypatch):
    factory = Mock(return_value=Mock(return_value=YES))
    monkeypatch.setattr(nli, "LocalNLI", factory)
    nli.local_scorer.cache_clear()
    try:
        verify_claim("Exact.", "Exact.", mode="hybrid")
        factory.assert_not_called()
        for _ in range(2):
            verify_claim("Delivery is free.", "Shipping costs nothing.", mode="hybrid")
        factory.assert_called_once_with()
    finally:
        nli.local_scorer.cache_clear()

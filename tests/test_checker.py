import json
import subprocess
import sys

import pytest

from groundcheck import check_answer, verify_claim
from groundcheck.checker import token_coverage
from groundcheck.text_utils import content_tokens, extract_claims, normalized_tokens, split_evidence


@pytest.mark.parametrize("reference", ["", " \t\n", "...\n•"])
def test_reference_requires_a_usable_passage(reference):
    with pytest.raises(ValueError, match="Reference"):
        check_answer(reference, "")


@pytest.mark.parametrize("reference,answer", [(None, ""), ("Alpha", 3)])
def test_text_inputs_required(reference, answer):
    with pytest.raises(TypeError, match="strings"):
        check_answer(reference, answer)


def test_unknown_mode_is_an_input_error():
    with pytest.raises(ValueError, match="Unknown mode"):
        check_answer("Alpha", "Alpha", mode="other")


def test_normalization_keeps_meaningful_tokens():
    assert normalized_tokens('“You CAN’T pay   −$2.50 unless eligible.”') == (
        "you", "can", "not", "pay", "-", "$", "2.50", "unless", "eligible"
    )
    assert normalized_tokens("Only 0.5% or £.50 per day") == (
        "only", "0.5", "%", "or", "£", ".50", "per", "day"
    )
    assert content_tokens(normalized_tokens("A user may pay if and only if eligible")) == {
        "user", "may", "pay", "if", "and", "only", "eligible"
    }


def test_units_keep_original_text_and_do_not_split_conjunctions():
    text = '• Alpha costs 2.50 if active\n  and ready.\n2) “Beta?” Gamma!'
    expected = ["Alpha costs 2.50 if active\n  and ready.", "“Beta?”", "Gamma!"]
    assert [(u.id, u.text) for u in split_evidence(text)] == list(zip(["E1", "E2", "E3"], expected))
    claims, skipped = extract_claims(text)
    assert [(c.id, c.text) for c in claims] == list(zip(["C1", "C2", "C3"], expected))
    assert skipped == []


def test_abbreviation_paragraph_and_unpunctuated_bullets():
    text = "Dr. Lane checks\nlabels\n\n- Alpha\n* Beta or Gamma"
    assert [c.text for c in extract_claims(text)[0]] == [
        "Dr. Lane checks\nlabels", "Alpha", "Beta or Gamma"
    ]


def test_numeric_answer_is_kept():
    assert [c.text for c in extract_claims("30.")[0]] == ["30."]


@pytest.mark.parametrize("mode", ["baseline", "guarded", "strict"])
def test_geographic_restriction_is_part_of_the_same_passage(mode):
    reference = "In the U.S. returns are free."
    assert [(p.id, p.text) for p in split_evidence(reference)] == [("E1", reference)]
    exact = check_answer(reference, reference, mode=mode)["claims"]
    assert [(c["claim_text"], c["verdict"], c["evidence_text"]) for c in exact] == [
        (reference, "supported", reference)
    ]
    broad = check_answer(reference, "Returns are free.", mode=mode)["claims"][0]
    assert (broad["evidence_id"], broad["evidence_text"]) == ("E1", reference)
    # Complete, ordered claim-side overlap can still drop the geographic modifier.
    assert broad["verdict"] == ("unsupported" if mode == "strict" else "supported")
    assert verify_claim(reference, "Canadian customers pay no postage.", mode=mode)["verdict"] == "unsupported"


def test_dotted_initialisms_mid_sentence_and_at_a_real_boundary():
    text = "In the U.K.\nreturns are free. We deliver to the U.S. Fees apply."
    assert [p.text for p in split_evidence(text)] == [
        "In the U.K.\nreturns are free.", "We deliver to the U.S.", "Fees apply."
    ]


def test_leading_location_is_kept_with_a_capitalized_continuation():
    text = "In the U.S. Virgin Islands shipping takes 5 days."
    assert [p.text for p in split_evidence(text)] == [text]


@pytest.mark.parametrize("mode", ["baseline", "guarded", "strict"])
def test_question_cannot_support_an_assertion_but_faq_answer_can(mode):
    reference = "Returns are free? No."
    rejected = check_answer(reference, "Returns are free.", mode=mode)["claims"][0]
    assert rejected["verdict"] == "unsupported"
    assert rejected["coverage"] == 0
    assert rejected["evidence_id"] is None
    no = verify_claim(reference, "No.", mode=mode)
    assert (no["verdict"], no["evidence_id"], no["evidence_text"]) == ("supported", "E2", "No.")
    faq = "Question: How long does shipping take\nAnswer: Shipping takes 5 days."
    answer = verify_claim(faq, "Shipping takes 5 days.", mode=mode)
    assert (answer["verdict"], answer["evidence_id"], answer["evidence_text"]) == (
        "supported", "E2", "Answer: Shipping takes 5 days."
    )


@pytest.mark.parametrize("mode", ["baseline", "guarded", "strict"])
def test_question_only_reference_returns_an_uncited_rejection(mode):
    result = check_answer('“Returns are free?”\nQ: Free returns', "Returns are free.", mode=mode)
    claim = result["claims"][0]
    assert result["overall_verdict"] == claim["verdict"] == "unsupported"
    assert claim["reason_code"] == "no_eligible_evidence"
    assert claim["evidence_id"] is claim["evidence_text"] is claim["evidence_role"] is None
    assert claim["rule_outcomes"] == {"eligible_evidence": "fail"}


@pytest.mark.parametrize("claim", ["", " \t\n", "-", "...", "___", "•\n...", "1)", "2. ...", "🙂"])
def test_single_claim_requires_the_same_lexical_content_as_extraction(claim):
    reference = "A 24-month warranty applies."
    assert check_answer(reference, claim)["overall_verdict"] == "no_claims"
    for mode in ("baseline", "guarded", "strict"):
        with pytest.raises(ValueError, match="word or number"):
            verify_claim(reference, claim, mode=mode)


@pytest.mark.parametrize("claim", ["30.", "The.", "A 24-month warranty applies."])
def test_single_claim_preserves_valid_original_text(claim):
    result = verify_claim(claim, claim)
    assert (result["claim_text"], result["verdict"]) == (claim, "supported")


def test_skipped_fragments_do_not_get_ids():
    result = check_answer("Alpha", "•\n...\n- Alpha")
    assert result["skipped_fragments"] == [
        {"text": "•", "reason_code": "no_lexical_content"},
        {"text": "...", "reason_code": "no_lexical_content"},
    ]
    assert [c["claim_id"] for c in result["claims"]] == ["C1"]


@pytest.mark.parametrize("answer", ["", " \n ", "...\n•"])
def test_no_claims_is_never_supported(answer):
    result = check_answer("Alpha.", answer)
    assert result["overall_verdict"] == "no_claims"
    assert result["claims"] == []


def test_coverage_is_claim_sided_and_uses_unique_tokens():
    claim = content_tokens(normalized_tokens("Alpha alpha beta"))
    assert token_coverage(claim, {"alpha", "gamma", "delta"}) == 1 / 2
    assert token_coverage(set(), {"alpha"}) == 0


@pytest.mark.parametrize("reference,score,verdict,code", [
    ("alpha beta gamma delta", 4 / 5, "supported", "coverage_met"),
    ("alpha beta gamma", 3 / 5, "unsupported", "insufficient_coverage"),
])
def test_baseline_threshold(reference, score, verdict, code):
    result = check_answer(reference, "alpha beta gamma delta epsilon", mode="baseline")
    claim = result["claims"][0]
    assert claim["coverage"] == score
    assert claim["verdict"] == result["overall_verdict"] == verdict
    assert claim["reason_code"] == code
    assert claim["rule_outcomes"]["coverage_threshold"] == ("pass" if verdict == "supported" else "fail")


def test_public_functions_default_to_strict():
    reference = "We send customers a receipt by email."
    answer = "We send a receipt by email."
    result = check_answer(reference, answer)
    assert result == check_answer(reference, answer, mode="strict")
    assert result["method"] == "strict"
    assert verify_claim(reference, answer) == result["claims"][0]
    assert result["claims"][0]["reason_code"] == "sequence_mismatch"


def test_no_cross_passage_support_and_stable_tie():
    claim = check_answer("Alpha beta. Gamma delta.", "Alpha beta gamma delta.", mode="baseline")["claims"][0]
    assert (claim["coverage"], claim["verdict"]) == (0.5, "unsupported")
    assert (claim["evidence_id"], claim["evidence_text"], claim["evidence_role"]) == (
        "E1", "Alpha beta.", "closest"
    )


def test_strict_checks_all_top_ties_and_preserves_display_text():
    claim = check_answer("Extra words here. “WORDS here!”", "Words here.", mode="strict")["claims"][0]
    assert claim == {
        "claim_id": "C1", "claim_text": "Words here.", "verdict": "supported",
        "evidence_id": "E2", "evidence_text": "“WORDS here!”", "evidence_role": "supporting",
        "coverage": 1.0, "reason_code": "exact_match",
        "reason": "The normalized token sequences match.",
        "rule_outcomes": {"exact_token_sequence": "pass"}, "method": "strict",
    }


@pytest.mark.parametrize("answer", ["Beta alpha", "Alpha beta beta", "The alpha beta"])
def test_strict_preserves_order_repetitions_and_articles(answer):
    claim = check_answer("Alpha beta", answer, mode="strict")["claims"][0]
    assert (claim["coverage"], claim["reason_code"], claim["verdict"]) == (
        1.0, "sequence_mismatch", "unsupported"
    )


def test_strict_can_match_an_article_only_passage():
    claim = check_answer("The.", "the", mode="strict")["claims"][0]
    assert (claim["verdict"], claim["coverage"], claim["evidence_id"]) == ("supported", 0, "E1")


@pytest.mark.parametrize("mode", ["baseline", "strict"])
def test_aggregation_and_absent_evidence(mode):
    result = check_answer("Alpha.", "Alpha. Zeta.", mode=mode)
    assert result["method"] == mode
    assert [c["verdict"] for c in result["claims"]] == ["supported", "unsupported"]
    assert result["overall_verdict"] == "mixed"
    closest = result["claims"][1]
    assert closest["coverage"] == 0
    assert closest["evidence_id"] is closest["evidence_text"] is closest["evidence_role"] is None


def test_cli_reads_files_and_matches_function_result(tmp_path):
    reference = tmp_path / "reference.txt"
    answer = tmp_path / "answer.txt"
    reference.write_text("Alpha.", encoding="utf-8-sig")
    answer.write_text("Beta.", encoding="utf-8")
    run = subprocess.run(
        [sys.executable, "-m", "groundcheck", "--reference", str(reference),
         "--answer", str(answer), "--mode", "strict"],
        capture_output=True, text=True, check=True,
    )
    assert json.loads(run.stdout) == check_answer("Alpha.", "Beta.", mode="strict")


def test_cli_reports_missing_file_on_stderr(tmp_path):
    missing = str(tmp_path / "missing.txt")
    run = subprocess.run(
        [sys.executable, "-m", "groundcheck", "--reference", missing, "--answer", missing],
        capture_output=True, text=True,
    )
    assert run.returncode == 2
    assert run.stdout == ""
    assert "missing.txt" in run.stderr

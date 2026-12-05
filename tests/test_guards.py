import pytest

from groundcheck import check_answer


def verify(reference, claim):
    return check_answer(reference, claim, mode="guarded")["claims"][0]


def test_full_coverage_with_inapplicable_features():
    claim = verify("Members request a paper copy.", "Members request a copy.")
    assert claim["verdict"] == "supported"
    assert claim["reason_code"] == "guards_passed"
    assert claim["rule_outcomes"] == {
        "r1_complete_coverage": "pass", "r2_ordered_tokens": "pass",
        "r3_numbers_units": "not_applicable", "r4_negation": "not_applicable",
        "r5_qualifications": "not_applicable", "r6_conditions": "not_applicable",
    }


def test_added_information_and_empty_content_fail_coverage():
    added = verify("Members request a copy.", "Members request a free copy.")
    assert added["verdict"] == "unsupported"
    assert added["rule_outcomes"]["r1_complete_coverage"] == "fail"
    empty = verify("The.", "the")
    assert empty["verdict"] == "unsupported"
    assert empty["rule_outcomes"]["r2_ordered_tokens"] == "not_applicable"


@pytest.mark.parametrize("answer", ["Insurers reimburse members.", "Members reimburse insurers insurers."])
def test_order_and_repetitions_despite_full_coverage(answer):
    claim = verify("Members reimburse insurers.", answer)
    assert claim["rule_outcomes"]["r1_complete_coverage"] == "pass"
    assert (claim["verdict"], claim["reason_code"]) == ("unsupported", "order_mismatch")


@pytest.mark.parametrize("given,changed", [
    ("10 days", "15 days"), ("10 days", "10 weeks"),
    ("10 business days", "10 days"), ("24-month", "12-month"),
    ("24/7", "24/5"), ("12.5%", "12.5"), ("$20", "€20"),
    ("20 USD", "20"), ("up to 10 days", "10 days"),
    ("-$2.50", "$2.50"), ("5 dollars per day", "5 dollars per week"),
])
def test_quantities_and_units(given, changed):
    reference = f"The plan specifies {given}."
    preserved = verify(reference, reference)
    assert (preserved["verdict"], preserved["rule_outcomes"]["r3_numbers_units"]) == ("supported", "pass")
    altered = verify(reference, f"The plan specifies {changed}.")
    assert (altered["verdict"], altered["reason_code"]) == ("unsupported", "numeric_mismatch")
    assert altered["rule_outcomes"]["r3_numbers_units"] == "fail"


def test_numeric_values_are_bound_to_units_inside_one_passage():
    claim = verify("Allow 10 days and 5 weeks.", "Allow 10 weeks.")
    assert claim["coverage"] == 1.0
    assert claim["rule_outcomes"]["r2_ordered_tokens"] == "pass"
    assert claim["rule_outcomes"]["r3_numbers_units"] == "fail"


@pytest.mark.parametrize("reference,matching,opposite", [
    ("Members cannot transfer.", "Members can’t transfer.", "Members can transfer."),
    ("No returns permitted.", "No returns permitted.", "Returns permitted."),
    ("Fees never apply.", "Fees never apply.", "Fees apply."),
    ("Ships without insurance.", "Ships without insurance.", "Ships with insurance."),
])
def test_explicit_polarity(reference, matching, opposite):
    preserved = verify(reference, matching)
    assert (preserved["verdict"], preserved["rule_outcomes"]["r4_negation"]) == ("supported", "pass")
    altered = verify(reference, opposite)
    assert (altered["verdict"], altered["rule_outcomes"]["r4_negation"]) == ("unsupported", "fail")


def test_added_negation_on_an_affirmative_passage():
    affirmative = verify("Fees do apply.", "Fees do apply.")
    assert affirmative["verdict"] == "supported"
    assert affirmative["rule_outcomes"]["r4_negation"] == "not_applicable"
    denied = verify("Fees do apply.", "Fees do not apply.")
    assert (denied["verdict"], denied["rule_outcomes"]["r4_negation"]) == ("unsupported", "fail")


@pytest.mark.parametrize("reference,changed", [
    ("Refunds may take days.", "Refunds take days."),
    ("Refunds might arrive.", "Refunds will arrive."),
    ("Returns are usually free.", "Returns are always free."),
    ("Returns typically ship.", "Returns ship."),
    ("Returns generally ship.", "Returns ship."),
    ("It takes approximately 5 days.", "It takes 5 days."),
    ("Some members qualify.", "All members qualify."),
    ("Customers must apply.", "Customers apply."),
    ("Members can apply.", "Members must apply."),
])
def test_qualification_preservation_and_strength(reference, changed):
    preserved = verify(reference, reference)
    assert (preserved["verdict"], preserved["rule_outcomes"]["r5_qualifications"]) == ("supported", "pass")
    altered = verify(reference, changed)
    assert altered["rule_outcomes"]["r5_qualifications"] == "fail"
    assert altered["verdict"] == "unsupported"


@pytest.mark.parametrize("tail", [
    "if stock lasts", "unless stock expires", "except during holidays",
    "once payment clears", "when stock arrives", "until stock expires",
    "provided that payment clears", "subject to stock limits",
])
def test_condition_content_is_preserved_or_omitted(tail):
    reference = f"Offers apply {tail}."
    preserved = verify(reference, reference)
    assert (preserved["verdict"], preserved["rule_outcomes"]["r6_conditions"]) == ("supported", "pass")
    omitted = verify(reference, "Offers apply.")
    assert omitted["rule_outcomes"]["r1_complete_coverage"] == "pass"
    assert (omitted["verdict"], omitted["rule_outcomes"]["r6_conditions"]) == ("unsupported", "fail")


def test_open_box_condition_must_retain_its_content():
    reference = "The warranty covers accidental damage only during Open Box Delivery."
    preserved = verify(reference, reference.lower())
    assert (preserved["verdict"], preserved["rule_outcomes"]["r6_conditions"]) == ("supported", "pass")
    altered = verify(reference, "The warranty covers accidental damage only during delivery.")
    assert altered["coverage"] == 1.0
    assert altered["rule_outcomes"]["r5_qualifications"] == "pass"
    assert (altered["verdict"], altered["rule_outcomes"]["r6_conditions"]) == ("unsupported", "fail")
    blanket = verify(reference, "The warranty covers accidental damage.")
    assert blanket["verdict"] == "unsupported"
    assert blanket["rule_outcomes"]["r5_qualifications"] == "fail"
    assert blanket["rule_outcomes"]["r6_conditions"] == "fail"


def test_all_six_failures_reported_for_one_passage():
    claim = verify("You may not return within 10 days unless sealed.", "You must return within 20 weeks.")
    assert claim["verdict"] == "unsupported"
    assert len(claim["rule_outcomes"]) == 6
    assert set(claim["rule_outcomes"].values()) == {"fail"}
    assert claim["coverage"] == 0.5
    assert claim["reason_code"] == "numeric_mismatch"


def test_weak_overlap_changes_only_the_primary_explanation():
    claim = verify("Customers must submit replacement requests within 10 days of delivery.",
                   "Customers receive free annual maintenance.")
    assert claim["coverage"] == 1 / 5
    assert (claim["verdict"], claim["reason_code"]) == ("unsupported", "insufficient_evidence")
    assert claim["evidence_role"] == "closest"
    assert claim["rule_outcomes"] == {
        "r1_complete_coverage": "fail", "r2_ordered_tokens": "fail",
        "r3_numbers_units": "fail", "r4_negation": "not_applicable",
        "r5_qualifications": "fail", "r6_conditions": "not_applicable",
    }


def test_guarded_checks_tied_passages_separately():
    restricted = "Members may request refunds."
    answer = "Members request refunds."
    success = verify(f"{restricted} {answer}", answer)
    assert (success["evidence_id"], success["verdict"]) == ("E2", "supported")
    failure = verify(f"{restricted} Refunds request members.", answer)
    assert (failure["evidence_id"], failure["verdict"], failure["evidence_role"]) == (
        "E1", "unsupported", "closest"
    )
    assert failure["rule_outcomes"]["r5_qualifications"] == "fail"


@pytest.mark.xfail(strict=True, reason="A restrictive adjective can disappear without triggering a cue.")
def test_diagnostic_restrictive_adjective():
    claim = verify("Premium members receive refunds.", "Members receive refunds.")
    assert claim["verdict"] == "unsupported"

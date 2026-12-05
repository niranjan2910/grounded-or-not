"""Six local checks over the normalized tokens of one claim and one passage."""

from collections.abc import Sequence
import re

from .text_utils import content_sequence


_NEGATIONS = {"not", "no", "never", "without"}
_QUALIFIERS = set(
    "can could may might must should shall will would usually typically generally "
    "approximately about roughly sometimes often rarely occasionally some any all "
    "each every always only most many few".split()
)
_CONDITIONS = {"if", "unless", "except", "only", "once", "when", "until"}

# Match whole tokens in the space-joined normalized sequence. Keep literal values
# and separators so comparing matches requires both the amount and its unit.
_NUMBER = r"(?:\d+(?:[.,:]\d+)*|\.\d+)"
_CURRENCY = r"(?:[$£€¥₹]|usd|eur|gbp|inr|dollars?|euros?|pounds?|rupees?|cents?)"
_UNIT = (
    rf"(?:{_CURRENCY}|%|percent(?:age)?|seconds?|minutes?|hours?|days?|weeks?|"
    r"months?|years?|business days?|working days?|calendar days?|kg|km|gb|mb)"
)
_QUANTITY = re.compile(
    rf"(?<!\S)(?:(?:up to|at least|at most|more than|less than|within|under|over) )?"
    rf"(?:[+-] )?(?:{_CURRENCY} )?(?:[+-] )?{_NUMBER}(?: / {_NUMBER})?"
    rf"(?: (?:- )?{_UNIT})?(?: (?:per|/) {_UNIT})?(?!\S)"
)


def _condition_tail(tokens: tuple[str, ...]) -> tuple[str, ...]:
    for i, token in enumerate(tokens):
        if token in _CONDITIONS or tokens[i:i + 2] in (("provided", "that"), ("subject", "to")):
            return tokens[i:]
    return ()


def _feature_status(claim: Sequence[str], evidence: Sequence[str]) -> str:
    if not claim and not evidence:
        return "not_applicable"
    return "pass" if claim == evidence else "fail"


def guard_outcomes(claim: tuple[str, ...], evidence: tuple[str, ...], coverage: float) -> dict[str, str]:
    meaningful = content_sequence(claim)
    remaining = iter(content_sequence(evidence))
    # Membership consumes the iterator through the match, including repeats.
    ordered = all(token in remaining for token in meaningful)
    outcomes = {
        "r1_complete_coverage": "pass" if coverage == 1.0 else "fail",
        "r2_ordered_tokens": ("pass" if ordered else "fail") if meaningful else "not_applicable",
        "r3_numbers_units": _feature_status(
            _QUANTITY.findall(" ".join(claim)), _QUANTITY.findall(" ".join(evidence))
        ),
        "r4_negation": _feature_status(
            [t for t in claim if t in _NEGATIONS], [t for t in evidence if t in _NEGATIONS]
        ),
        "r5_qualifications": _feature_status(
            [t for t in claim if t in _QUALIFIERS], [t for t in evidence if t in _QUALIFIERS]
        ),
        "r6_conditions": _feature_status(_condition_tail(claim), _condition_tail(evidence)),
    }
    return outcomes


# Prefer specific evidence differences in the primary code. Explain every failure.
_FAILURES = {
    "r3_numbers_units": ("numeric_mismatch", "The numerical expressions or their units differ."),
    "r4_negation": ("negation_mismatch", "The explicit negation markers differ."),
    "r6_conditions": ("condition_mismatch", "A condition or its following text differs."),
    "r5_qualifications": ("qualification_mismatch", "The qualification markers differ."),
    "r1_complete_coverage": ("incomplete_coverage", "The claim lacks full content-token coverage."),
    "r2_ordered_tokens": ("order_mismatch", "The full claim content sequence cannot be matched in order."),
}


def explain_guards(outcomes: dict[str, str], coverage: float) -> tuple[str, str]:
    failures = [detail for rule, detail in _FAILURES.items() if outcomes[rule] == "fail"]
    if failures:
        if coverage < 0.5:
            return "insufficient_evidence", f"The closest passage covers only {coverage:.1%} of claim content tokens."
        return failures[0][0], " ".join(message for _, message in failures)
    return "guards_passed", "One passage passed all applicable guards."

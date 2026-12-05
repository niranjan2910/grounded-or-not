"""Compare each extracted claim with a single reference passage."""

from .guards import explain_guards, guard_outcomes
from .hybrid import DEFAULT_STRATEGY, Hybrid, Scorer
from .text_utils import (
    Passage, content_tokens, evidence_statement, extract_claims, has_lexical_content,
    normalized_tokens, split_evidence,
)


BASELINE_THRESHOLD = 0.8
DEFAULT_MODE = "strict"
MODES = ("baseline", "strict", "guarded", "hybrid")


def token_coverage(claim: set[str], evidence: set[str]) -> float:
    """Fraction of distinct claim content tokens found in one evidence unit."""
    if not claim:
        return 0.0
    return len(claim & evidence) / len(claim)


def _verify_claim(claim: Passage, evidence: list[Passage], mode: str, hybrid: Hybrid | None) -> dict:
    claim_sequence = normalized_tokens(claim.text)
    claim_content = content_tokens(claim_sequence)
    ranked = []
    for passage in evidence:
        statement = evidence_statement(passage.text)
        if statement is None:
            continue
        sequence = normalized_tokens(statement)
        coverage = token_coverage(claim_content, content_tokens(sequence))
        ranked.append((coverage, passage, sequence))

    best_score = max((score for score, _, _ in ranked), default=0.0)
    top = [(passage, seq) for score, passage, seq in ranked if score == best_score]
    chosen = top[0][0] if top else None
    if not top:
        passed = False
        outcomes = {"eligible_evidence": "fail"}
        code = "no_eligible_evidence"
        reason = "The reference contains no eligible statement to compare with this claim."
    elif mode in ("strict", "hybrid"):
        matches = [passage for passage, seq in top if seq == claim_sequence]
        passed = bool(matches)
        if passed:
            chosen = matches[0]
        outcomes = {"exact_token_sequence": "pass" if passed else "fail"}
        code = "exact_match" if passed else "sequence_mismatch"
        reason = (
            "The normalized token sequences match."
            if passed else "No individual passage has the same normalized token sequence."
        )
    elif mode == "guarded":
        candidates = [
            (passage, guard_outcomes(claim_sequence, sequence, best_score))
            for passage, sequence in top
        ]
        chosen, outcomes = next(
            (candidate for candidate in candidates if "fail" not in candidate[1].values()),
            candidates[0],
        )
        passed = "fail" not in outcomes.values()
        code, reason = explain_guards(outcomes, best_score)
    else:
        # Every top candidate has the same score and thus the same baseline verdict.
        passed = best_score >= BASELINE_THRESHOLD
        outcomes = {"coverage_threshold": "pass" if passed else "fail"}
        code = "coverage_met" if passed else "insufficient_coverage"
        matched = len(claim_content & content_tokens(top[0][1]))
        reason = (
            f"Matched {matched} of {len(claim_content)} distinct claim content tokens. "
            f"Coverage {best_score:.3f} {'meets' if passed else 'is below'} "
            f"the {BASELINE_THRESHOLD:.2f} threshold."
        )

    cite = passed or best_score > 0
    result = {
        "claim_id": claim.id,
        "claim_text": claim.text,
        "verdict": "supported" if passed else "unsupported",
        "evidence_id": chosen.id if cite else None,
        "evidence_text": chosen.text if cite else None,
        "evidence_role": ("supporting" if passed else "closest") if cite else None,
        "coverage": best_score,
        "reason_code": code,
        "reason": reason,
        "rule_outcomes": outcomes,
        "method": mode,
    }
    if hybrid is not None:
        return hybrid.verify(result, claim_sequence, ranked)
    return result


def _prepare_evidence(reference: str, text: str, mode: str) -> list[Passage]:
    if not isinstance(reference, str) or not isinstance(text, str):
        raise TypeError("Reference and answer must both be strings.")
    if mode not in MODES:
        raise ValueError(f"Unknown mode {mode!r}. Choose one of {', '.join(MODES)}.")
    evidence = split_evidence(reference)
    if not evidence:
        raise ValueError("Reference must contain at least one passage with a word or number.")
    return evidence


def verify_claim(reference: str, claim: str, *, mode: str = DEFAULT_MODE,
                 strategy: str = DEFAULT_STRATEGY, threshold: float | None = None,
                 scorer: Scorer | None = None) -> dict:
    """Verify one caller-supplied claim. Raise ValueError if it has no lexical content."""
    evidence = _prepare_evidence(reference, claim, mode)
    if not has_lexical_content(claim):
        raise ValueError("An individual claim must contain a word or number outside a list marker.")
    hybrid = Hybrid(strategy, threshold, scorer) if mode == "hybrid" else None
    return _verify_claim(Passage("C1", claim), evidence, mode, hybrid)


def check_answer(reference: str, answer: str, *, mode: str = DEFAULT_MODE,
                 strategy: str = DEFAULT_STRATEGY, threshold: float | None = None,
                 scorer: Scorer | None = None) -> dict:
    """Check an answer. Invalid references raise ValueError, empty answers yield no_claims."""
    evidence = _prepare_evidence(reference, answer, mode)

    claims, skipped = extract_claims(answer)
    hybrid = Hybrid(strategy, threshold, scorer) if mode == "hybrid" else None
    results = [_verify_claim(claim, evidence, mode, hybrid) for claim in claims]
    verdicts = {result["verdict"] for result in results}
    if not verdicts:
        overall = "no_claims"
    elif len(verdicts) == 1:
        overall = next(iter(verdicts))
    else:
        overall = "mixed"

    return {
        "method": mode,
        "overall_verdict": overall,
        "claims": results,
        "skipped_fragments": skipped,
    }

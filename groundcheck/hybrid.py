"""Passage-local deterministic vetoes followed by optional semantic verification."""

from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass

from .guards import guard_outcomes
from .nli import MODEL, REVISION, local_scorer
from .text_utils import content_sequence, evidence_statement

STRATEGIES = ("forward", "bidirectional")
DEFAULT_STRATEGY = "bidirectional"
STRATEGY_THRESHOLDS = {"forward": 0.95, "bidirectional": 0.99}
Scorer = Callable[[str, str], dict[str, float]]


def entails(scores: dict[str, float], threshold: float) -> bool:
    value = scores["entailment"]
    return value >= threshold and value > max(scores["contradiction"], scores["neutral"])


@dataclass
class Hybrid:
    strategy: str
    threshold: float | None
    scorer: Scorer | None

    def __post_init__(self):
        if self.strategy not in STRATEGIES:
            raise ValueError("Unknown hybrid strategy. Choose forward or bidirectional.")
        if self.threshold is None:
            self.threshold = STRATEGY_THRESHOLDS[self.strategy]
        if not 0 <= self.threshold <= 1:
            raise ValueError("Hybrid threshold must be between 0 and 1.")

    def verify(self, strict_result, claim_sequence, candidates):
        result = dict(strict_result, method="hybrid", verdict_source="deterministic",
                      strategy=self.strategy, threshold=self.threshold, model_id=MODEL, model_revision=REVISION,
                      forward_scores=None, reverse_scores=None, nli_calls=0)
        if result["verdict"] == "supported" or not candidates:
            return result

        claim = result["claim_text"]
        claim_words = content_sequence(claim_sequence)
        calls = 0
        best_key = None
        for coverage, passage, sequence in candidates:
            checks = guard_outcomes(claim_sequence, sequence, coverage)
            diagnostics = {k: checks.pop(k) for k in ("r1_complete_coverage", "r2_ordered_tokens")}
            words = content_sequence(sequence)
            same_words = Counter(claim_words) == Counter(words)
            checks["same_token_order"] = (
                ("pass" if words == claim_words else "fail") if same_words else "not_applicable"
            )
            failures = [k for k, status in checks.items() if status == "fail"]
            forward = reverse = None
            if failures:
                passed = False
                code = "factual_veto"
                reason = "Passage failed the following safeguards: " + ", ".join(failures) + "."
                strength = -1.0
            else:
                scorer = self.scorer if self.scorer is not None else local_scorer()
                premise = evidence_statement(passage.text)
                forward = scorer(premise, claim)
                calls += 1
                directions = [forward]
                if self.strategy == "bidirectional":
                    reverse = scorer(claim, premise)
                    calls += 1
                    directions.append(reverse)
                passed = all(entails(scores, self.threshold) for scores in directions)
                strength = min(scores["entailment"] for scores in directions)
                code = "nli_entailment" if passed else "nli_insufficient_entailment"
                reason = ("Entailment ranked first and met the threshold in every required direction."
                          if passed else "Entailment was not the unique highest class at or above the threshold in every required direction.")
            # Prefer support, then the strongest tested semantic comparison. On
            # all-veto rejections, lexical coverage selects the closest passage.
            key = (passed, strength, coverage)
            if best_key is None or key > best_key:
                best_key = key
                cite = forward is not None or coverage > 0
                result.update(verdict="supported" if passed else "unsupported",
                              verdict_source="nli" if forward is not None else "deterministic",
                              coverage=coverage, evidence_id=passage.id if cite else None,
                              evidence_text=passage.text if cite else None,
                              evidence_role=("supporting" if passed else "closest") if cite else None,
                              reason_code=code, reason=reason, rule_outcomes=checks,
                              lexical_diagnostics=diagnostics, forward_scores=forward, reverse_scores=reverse)
        result["nli_calls"] = calls
        return result

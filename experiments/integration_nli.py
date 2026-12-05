"""Run explicitly with pytest after preparing the optional pinned snapshot."""

from groundcheck import verify_claim
from groundcheck.nli import REVISION


def test_real_refund_paraphrase_in_both_directions():
    result = verify_claim("Refunds can be given within 30 days.",
                          "You can get back your money within 30 days.", mode="hybrid")
    assert (result["verdict"], result["verdict_source"], result["nli_calls"]) == ("supported", "nli", 2)
    assert result["model_revision"] == REVISION
    for scores in (result["forward_scores"], result["reverse_scores"]):
        assert abs(sum(scores.values()) - 1) < 1e-6
        assert scores["entailment"] >= 0.99

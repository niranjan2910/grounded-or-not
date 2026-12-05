# Engineering notes

## A. Initial approach

We started with claim-side token coverage because a reviewer can trace a score to words in one policy passage. In the warranty demo, changing 24 months to 12 retained 6/7 claim tokens. Changing the replacement deadline from 10 days to 15 retained 9/10. Both passed the 0.8 baseline. I accepted Codex’s recommendation to compare independently selectable modes. Guarded verification added checks for coverage, order, quantities, negation, qualifications and conditions. I chose strict as the default under our predefined criterion of lowest development escape rate, followed by supported recall. Strict accepted 0/11 unsupported claims and recovered 6/9 supported claims. Guarded accepted 1/11 and recovered 7/9. [Deterministic results](eval/RESULTS.md)

## B. My architectural contributions

Before implementation, I identified a vocabulary change that preserves the policy meaning.

> Reference — Refunds can be given within 30 days.
>
> Claim — You can get back your money within 30 days.

I proposed NLI both as a final semantic verifier after deterministic checks and as a fallback for claims rejected over vocabulary differences. We refined these ideas into passage-level factual safeguards followed by optional semantic verification. After reviewing the hybrid results, I questioned whether NLI had resolved the remaining grounding errors. That question led me to propose a document-level alternative.

## C. Experimental findings and NLI limitations

All three deterministic methods rejected my refund paraphrase. Both hybrids recovered it. In the raw model experiment, forward entailment scored the unsupported premium-members shipping generalization at 0.9934, above the valid refund paraphrase at 0.9921. Dropping the U.S. restriction also scored highly at 0.9878. Reverse inference rejected those generalizations, but also rejected a valid refund summary that omitted a separate shipping fact. In the hybrid pipeline, the extra shipping quantity vetoed that summary before inference.

Across 42 claims, forward recovered 4/5 tagged paraphrases and bidirectional recovered 1/5. All five approaches accepted a store-credit claim despite the next sentence excluding group bookings. The model also classified an unrelated postcard-sales passage as contradicting a bicycle-storage claim. Its class scores do not give calibrated probabilities of factual correctness. A separate extraction test showed that strict accepts the article-only claim “the” against “The.” at zero content-token coverage. [Eight smoke diagnostics](experiments/NLI_SMOKE.md) · [Hybrid results](eval/HYBRID_RESULTS.md)

## D. Alternative architectures considered

**My local LLM proposal.** I questioned whether NLI was still necessary if an instruction-following LLM could verify claims. I proposed using a free local model through Ollama as the sole semantic verifier, replacing NLI and avoiding a second model in the pipeline. After claim extraction and selective deterministic safeguards, the model would see the complete reference. Its grounding-specific system prompt would require reference-only judgments, recognize valid paraphrases and partial summaries, and preserve restrictions, conditions and exceptions. An evidence-validation step would check the returned citation. I suggested limiting output to concise JSON with a supported, unsupported or partially supported verdict, a short justification and relevant evidence. Limiting explanation tokens aimed to reduce local inference latency and computation, and potentially token charges in a hosted deployment. The architecture and token-saving proposal remained unimplemented and unbenchmarked.

**Claude’s structural alignment proposal.** Claude suggested using SequenceMatcher to flag token additions and omissions, relaxing checks for selected partial summaries, applying forward NLI and scanning the document for exceptions. Alignment cannot reliably determine which omissions change meaning. Added words can express a valid paraphrase, and a dropped conjunction clause can contain a mandatory condition. Keyword-based exception scans could raise false alarms. We deferred this design without implementing or evaluating it because additional special cases would increase maintenance work.

## E. Final engineering decision

After discussions with ChatGPT, Claude and Gemini, I retained all five approaches. The application meets the assessment requirements with a one-command, dependency-free strict demo. Across 42 evaluation claims, forward hybrid at 0.95 recovered eight supported claims that strict missed and introduced three new false acceptances. Bidirectional hybrid at 0.99 recovered one supported claim that strict missed without introducing any new false acceptances. I identified the reviewer cost of installing Ollama and downloading a multi-GB model. Local latency and RAM use were anticipated concerns. Adding another unvalidated model would complicate maintenance and reproduction. Document-level LLM grounding remains a future experiment.

<a id="candidate-label-review"></a>

## F. AI assistance and ownership

I adapted the three mandatory warranty examples from an earlier draft and reviewed all 42 evaluation labels, retaining them after considering alternative readings. ChatGPT and Claude helped with planning and architecture. Gemini provided an independent architectural review. Codex implemented the checker, wrote and ran tests, conducted evaluations and reviewed the code. I supplied D18. Codex authored the other synthetic evaluation cases, including the 12 fresh cases fixed before hybrid inference. Label review and the final architectural decisions were mine. [Label interpretations](DESIGN.md#label-interpretations)

I reviewed the source in VS Code, verified all three mandatory examples in the default demo, and tested my refund paraphrase in strict, guarded and hybrid modes. I ran the full pytest suite (129 passed, one expected failure) and reproduced the recorded results for the 30-claim deterministic evaluation and the 42-claim hybrid evaluation.

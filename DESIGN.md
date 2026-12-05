# Claim-level verification

The checker answers a local question for each extracted claim. Can one passage from the supplied reference pass the selected method's checks? A verdict of `unsupported` means the method could not establish support.

## Shared pipeline

1. Validate the inputs and split them at sentence, paragraph and list boundaries. Retain original text for display. Assign evidence and claim IDs in source order.
2. Normalize case, quotation marks and recognized contractions. Keep a full token sequence and a content-token view that excludes the articles *a*, *an* and *the*. Use a set for retrieval and an ordered sequence for comparisons that depend on repetition or order.
3. Rank each passage by the fraction of distinct claim content tokens it contains. An empty claim content set scores zero. Keep every passage tied for the highest score.
4. Apply the selected method. Baseline accepts at coverage ≥ 0.8. Strict requires identical full normalized sequences. Guarded checks all six rules against each tied candidate, including when another rule or another candidate already determines the verdict.
5. In the three deterministic modes, select the first qualifying passage in source order. A rejection cites the closest passage only when overlap is positive. A zero-overlap rejection has null evidence fields. A strict exact match can still cite a passage at zero coverage when both content-token sets are empty, as with reference “The.” and claim “the”. Return the rule outcomes for the selected comparison and aggregate the claim verdicts. Empty extraction yields `no_claims`.

### Sentence boundaries and evidence eligibility

A dotted initialism such as U.S. or U.K. stays attached to a lowercase continuation. An opening location phrase such as “In the U.S.” also stays attached before an uppercase name or number. A full sentence can still end at the initialism, as in “We deliver to the U.S. Fees apply.” Paragraph and list boundaries remain explicit. Capitalization and these short patterns are heuristics, so other ambiguous uses can still split incorrectly.

Evidence IDs are assigned before eligibility filtering. Passages ending in a question mark, including before closing quotes, and passages starting with a question label are ineligible in all modes. An FAQ label at the start of a line creates a boundary even when the preceding question lacks terminal punctuation. An answer label (`A:` or `Answer:`) is removed only from the comparison text. The citation keeps the original passage. If the reference has lexical text but no eligible statements, a claim receives `unsupported`, null evidence, and `no_eligible_evidence`; the only rule outcome is `eligible_evidence=fail` because no passage was compared. A bare “Yes.” or “No.” can be cited literally. The checker does not reconstruct a proposition from a question and its short answer.

Answer extraction and pre-segmented verification share a lexical-content check. A standalone claim must contain a letter or number outside a list marker. Invalid standalone input raises `ValueError`, while `check_answer` can skip fragments in a longer answer. An article-only input still has lexical content and retains the strict-mode edge case above.

Normalization uses Unicode NFC, case folding and explicit contraction expansions. Tokenization drops sentence punctuation and retains digits, decimal separators and operators used in expressions such as `24-month` and `24/7`. Segmentation preserves compound sentences and wrapped lines. A lexical fragment can be a heading or a question in an answer, so extraction does not establish that the fragment makes a factual assertion.

## Guard decisions

| Rule and output key | Passing condition |
| --- | --- |
| R1 `r1_complete_coverage` | Coverage is exactly 1. A claim with zero content tokens fails. |
| R2 `r2_ordered_tokens` | The claim's content tokens form a subsequence of the passage's content tokens. Each occurrence consumes one passage occurrence. Gaps allow short summaries. An empty content sequence makes R2 inapplicable. |
| R3 `r3_numbers_units` | Compare ordered lists of complete recognized numerical expressions, including repetitions. Each expression retains the literal digits, signs, recognized currency symbols/codes or names, and adjacent recognized units. Patterns cover durations, business and calendar days, percentages, hyphenated units, slash pairs such as 24/7, common bounds such as “up to” and simple per-unit rates. An additional quantity on either side fails the comparison. |
| R4 `r4_negation` | The ordered lists of explicit negation markers (*not*, *no*, *never*, *without*) are equal. Existing contraction expansion turns *cannot* and *can't* into *can not*. |
| R5 `r5_qualifications` | The ordered lists of recognized modal, frequency, quantity and approximation markers are equal, including repetitions. The comparison runs in both directions. For example, dropping *usually*, changing *may* to *must*, or changing *some* to *all* fails. The marker vocabulary lives in `groundcheck/guards.py`. |
| R6 `r6_conditions` | From the first recognized cue onward, the full normalized token sequence must be identical. Cues are *if*, *unless*, *except*, *only*, *once*, *when*, *until*, *provided that* and *subject to*. Comparing the entire tail retains the governed text and any later restrictions. In the warranty case, keeping “only during” while dropping “Open Box” fails this rule. |

For R3–R6 the status is `not_applicable` only when the feature is absent on both sides. A feature present on just one side fails. R1 always applies. Any failure rejects that candidate. Keeping all six outcomes makes it possible to see both a generic coverage failure and a specific numerical or polarity difference.

## Explanations and limits

A passing comparison returns `guards_passed`. On rejection with coverage below 0.5, the primary code is `insufficient_evidence`. For example, the annual-maintenance claim shares only “customers” with a passage containing a 10-day deadline. The explanation identifies weak overlap, while R3 still records the difference in quantities. At coverage of 0.5 or higher the primary code follows the order `numeric_mismatch`, `negation_mismatch`, `condition_mismatch`, `qualification_mismatch`, `incomplete_coverage`, then `order_mismatch`. All six outcomes remain available. The explanation threshold is applied after the verdict decision.

Gaps in R2 allow the checker to drop *premium* from “premium members.” R4 and R5 compare markers without resolving their grammatical scope. Implicit negation, restrictive adjectives, role attachment and coreference can escape these checks. R3 uses a finite grammar and unit vocabulary, performs no unit conversions and can reject summaries that omit an unrelated quantity. R6 protects everything after a cue, including words outside the condition if the condition comes first. It can reject legitimate rewordings and shorter summaries. Each verification uses a single passage and can miss an exception elsewhere in the document.

## Public result

`check_answer` returns the method, overall verdict, ordered claim results and skipped fragments. `verify_claim` returns one claim result directly. A claim records its ID and original text, binary verdict, coverage, reason code and explanation, rule outcomes, and evidence ID, text and role. Citations identify a supporting or closest passage. For a nonempty answer extraction, unanimous claim verdicts become the overall verdict and differing verdicts yield `mixed`. Both functions and the CLI default to strict. Supply strategy and threshold only with hybrid mode. The CLI rejects those options for deterministic modes. The Python functions ignore them there.

## Verification evaluation

`eval/cases.jsonl` supplies one explicit claim boundary, full reference, expected label, scenario, split and provenance per row. The expected verdict concerns support from the whole policy, including any stated exceptions. The evaluator calls the public `verify_claim(reference, claim, mode=...)` entry point. It shares the reference segmentation, retrieval and verification implementation with `check_answer` and bypasses answer extraction. A separate pytest check detects changes in extracted claim count, text or skipped content on these fixtures. The mandatory warranty examples stay in their own file and contribute zero rows to these metrics.

`python evaluate.py` prints split-level and pooled confusion counts with supported as the positive class. Escape rate divides false positives by actually unsupported claims. Supported recall divides true positives by actually supported claims. Supported precision divides true positives by predicted supports. Accuracy divides correct labels by all cases. Each rate includes its numerator and denominator. A zero denominator displays `0/0 (N/A)`. Paraphrase recall uses only cases tagged `genuine_paraphrase`. Every error includes the reference, claim, both labels, checker reason and all rule outcomes returned by that mode. The deterministic evaluation and checker run with the standard library. The optional hybrid comparison also needs the local NLI stack.

The split groups cases sharing the same reference. Use `--split dev` to see only the development run. The candidate approved strict as the default for `check_answer`, `verify_claim` and the CLI. The predefined criterion ranked modes by lowest development escape rate, then highest supported recall. Strict was the sole winner on escape rate, with 0/11 false acceptances versus 1/11 for guarded and 11/11 for baseline.

The recommendation was recorded before inspecting held-out predictions. Guarded and strict both accepted 1/4 unsupported held-out claims. Across both splits guarded scored higher on accuracy (24/30 versus 23/30) and supported recall (11/15 versus 9/15). These results qualify the recommendation. The original development criterion governed the decision. All three methods missed all three genuine paraphrases in this small synthetic sample. [Complete measured results](eval/RESULTS.md)

## Optional hybrid verification

The original 30 cases comprise 20 development and 10 held-out claims. By the hybrid experiment the held-out results had already been inspected. Codex fixed the labels of 12 additional synthetic claims before running hybrid predictions. The candidate has now reviewed all 42 labels. The eight smoke pairs are diagnostics with some development overlap. Neither those pairs nor the ten warranty-demo claims enter the 42-claim comparison.

1. Reuse the strict comparison. An exact eligible match supplies its usual citation and bypasses inference. Question-only references also finish deterministically. Exact matches retain the cross-sentence limitation, including H01's conflicting exception.
2. On a strict miss, consider every eligible passage. Retain R1 coverage and R2 order as lexical diagnostics. Apply R3–R6 as passage-local vetoes. Also veto reordered content tokens when the two multisets are identical, counting repetitions. This detects simple role reversals and can reject legitimate reordering. Ordinary vocabulary differences can reach NLI. No list of geographic or membership modifiers is used.
3. Score each surviving passage body and claim. Forward tests passage → claim. Bidirectional also tests claim → passage, a conservative approximation to semantic equivalence that can reject valid partial summaries. Entailment must be the unique highest class and meet the inclusive threshold in each required direction on the same passage. Low coverage cannot exclude a candidate.
4. Prefer passing candidates, then the greatest minimum entailment across required directions, then higher coverage, then earliest source order. If none passes, report the strongest semantic rejection, or the highest-coverage vetoed passage when none reached inference. A semantically tested rejection can have a citation at zero lexical overlap. The selected comparison records decision source, strategy, threshold, model ID and revision, scores in each tested direction and applicable safeguard outcomes. The claim also reports total directional scoring requests across candidates.

The optional runtime uses the smoke-tested CPU classifier, pinned local snapshot and verified label mapping. Identity activation yields raw logits followed by one class-wise softmax. These scores are uncalibrated for policy grounding. Missing dependencies and snapshot failures produce actionable errors when a semantic comparison is needed. The three deterministic modes and exact bypass require only the standard library.

### Selection and cost

The classifier is `cross-encoder/nli-deberta-v3-xsmall` at revision `a150876415327c80daeff35ca6f68f5ed8cf5c24`. The loader checks both label maps against the expected order of contradiction, entailment and neutral. The model is reused within a process. On initialization the CPU loader sets the process-wide PyTorch intra-op thread count to at most four, which also affects other PyTorch workloads in an embedding application.

Within an evaluation run, each ordered pair of strings is scored once and reused across strategies and thresholds. The checker reuses the loaded CPU model without retaining a global cache of user text. Per-method call counts describe requests without memoization. The report separately records physical executions after caching.

The development sweep minimizes total false acceptances, then newly introduced false acceptances over strict, then maximizes supported recall. Ties favor fewer directions and then the higher tested threshold. All six bidirectional thresholds had the same development predictions, selecting 0.99 by the final tie-breaker. Forward selected 0.95. On held-out, the frozen bidirectional configuration recovered 0/2 paraphrases. On the fresh synthetic split, it recovered 0/2, while forward recovered 2/2 and introduced two false acceptances. The earlier smoke cases are overlapping diagnostics. [Threshold sweep, measured timings and per-case decisions](eval/HYBRID_RESULTS.md)

## Label interpretations

The candidate retained the following labels after considering their alternative readings. Fresh cases use the same standalone customer-guidance interpretation. For example, omitting registration in F07 or Denmark in F08 broadens the audience or territory covered by the policy.

| Case | Retained label | Interpretation used for scoring |
| --- | --- | --- |
| D08 | unsupported | As standalone customer guidance, “Exchanges are available” leaves out the intact-seal requirement. As a general announcement, it could simply mean an exchange program exists. |
| D10 | unsupported | “Pickup is available daily” includes bank holidays on a literal reading. A routine schedule might leave holiday exceptions implicit. |
| D12 | unsupported | The unqualified week is read as a commitment. A conversational estimate could express the typical turnaround conveyed by “usually.” |
| D18 | supported | “You can get back your money” expresses the possibility of a refund and preserves the 30-day period. Reading “you” as confirming an individual customer's eligibility would require more evidence. |
| D19 | unsupported | In isolation, “members” broadens the policy beyond premium members. Earlier context restricting the audience to premium members could change that reading. |
| H01 | unsupported | The specific exclusion for group bookings qualifies the preceding universal statement. Quoting that first sentence alone omits an exception. |
| H02 | supported | Under the same exception reading as H01, the second sentence directly supports the group-booking exclusion. A strictly literal reading of both sentences could treat the policy as internally inconsistent. |
| H03 | supported | The label reads “cost nothing to set up” as a paraphrase of waiving the setup fee. A broader interpretation includes other costs incurred during setup. The policy establishes only the fee waiver. |

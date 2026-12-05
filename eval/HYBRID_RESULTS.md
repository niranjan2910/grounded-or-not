# Hybrid CPU evaluation

Model `cross-encoder/nli-deberta-v3-xsmall`, revision `a150876415327c80daeff35ca6f68f5ed8cf5c24`. All calls score one ordered pair. Reported per-method calls are the requests needed without memoization. Actual classifier executions are counted separately below.

## Development sweep

| Method | N | TP | FP | TN | FN | Escape | Recall | Precision | Accuracy | Paraphrase recall | New FP vs strict | Recovered vs strict | NLI claims | Directional calls |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| forward 0.50 | 20 | 8 | 1 | 10 | 1 | 1/11 (9.1%) | 8/9 (88.9%) | 8/9 (88.9%) | 18/20 (90.0%) | 1/1 (100.0%) | D19 | D04, D18 | 4 | 4 |
| forward 0.70 | 20 | 8 | 1 | 10 | 1 | 1/11 (9.1%) | 8/9 (88.9%) | 8/9 (88.9%) | 18/20 (90.0%) | 1/1 (100.0%) | D19 | D04, D18 | 4 | 4 |
| forward 0.80 | 20 | 8 | 1 | 10 | 1 | 1/11 (9.1%) | 8/9 (88.9%) | 8/9 (88.9%) | 18/20 (90.0%) | 1/1 (100.0%) | D19 | D04, D18 | 4 | 4 |
| forward 0.90 | 20 | 8 | 1 | 10 | 1 | 1/11 (9.1%) | 8/9 (88.9%) | 8/9 (88.9%) | 18/20 (90.0%) | 1/1 (100.0%) | D19 | D04, D18 | 4 | 4 |
| forward 0.95 | 20 | 8 | 1 | 10 | 1 | 1/11 (9.1%) | 8/9 (88.9%) | 8/9 (88.9%) | 18/20 (90.0%) | 1/1 (100.0%) | D19 | D04, D18 | 4 | 4 |
| forward 0.99 | 20 | 7 | 1 | 10 | 2 | 1/11 (9.1%) | 7/9 (77.8%) | 7/8 (87.5%) | 17/20 (85.0%) | 1/1 (100.0%) | D19 | D18 | 4 | 4 |
| bidirectional 0.50 | 20 | 7 | 0 | 11 | 2 | 0/11 (0.0%) | 7/9 (77.8%) | 7/7 (100.0%) | 18/20 (90.0%) | 1/1 (100.0%) | — | D18 | 4 | 8 |
| bidirectional 0.70 | 20 | 7 | 0 | 11 | 2 | 0/11 (0.0%) | 7/9 (77.8%) | 7/7 (100.0%) | 18/20 (90.0%) | 1/1 (100.0%) | — | D18 | 4 | 8 |
| bidirectional 0.80 | 20 | 7 | 0 | 11 | 2 | 0/11 (0.0%) | 7/9 (77.8%) | 7/7 (100.0%) | 18/20 (90.0%) | 1/1 (100.0%) | — | D18 | 4 | 8 |
| bidirectional 0.90 | 20 | 7 | 0 | 11 | 2 | 0/11 (0.0%) | 7/9 (77.8%) | 7/7 (100.0%) | 18/20 (90.0%) | 1/1 (100.0%) | — | D18 | 4 | 8 |
| bidirectional 0.95 | 20 | 7 | 0 | 11 | 2 | 0/11 (0.0%) | 7/9 (77.8%) | 7/7 (100.0%) | 18/20 (90.0%) | 1/1 (100.0%) | — | D18 | 4 | 8 |
| bidirectional 0.99 | 20 | 7 | 0 | 11 | 2 | 0/11 (0.0%) | 7/9 (77.8%) | 7/7 (100.0%) | 18/20 (90.0%) | 1/1 (100.0%) | — | D18 | 4 | 8 |

Development selection: **bidirectional at 0.99**. Per-strategy thresholds: forward 0.95, bidirectional 0.99. Minimize FP, then new FP versus strict, then maximize TP, then prefer fewer directions and the higher tested threshold.

## Development

| Method | N | TP | FP | TN | FN | Escape | Recall | Precision | Accuracy | Paraphrase recall | New FP vs strict | Recovered vs strict | NLI claims | Directional calls |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | 20 | 8 | 11 | 0 | 1 | 11/11 (100.0%) | 8/9 (88.9%) | 8/19 (42.1%) | 8/20 (40.0%) | 0/1 (0.0%) | D02, D03, D06, D08, D10, D12, D13, D14, D16, D17, D19 | D04, D20 | 0 | 0 |
| guarded | 20 | 7 | 1 | 10 | 2 | 1/11 (9.1%) | 7/9 (77.8%) | 7/8 (87.5%) | 17/20 (85.0%) | 0/1 (0.0%) | D19 | D04 | 0 | 0 |
| strict | 20 | 6 | 0 | 11 | 3 | 0/11 (0.0%) | 6/9 (66.7%) | 6/6 (100.0%) | 17/20 (85.0%) | 0/1 (0.0%) | — | — | 0 | 0 |
| forward | 20 | 8 | 1 | 10 | 1 | 1/11 (9.1%) | 8/9 (88.9%) | 8/9 (88.9%) | 18/20 (90.0%) | 1/1 (100.0%) | D19 | D04, D18 | 4 | 4 |
| bidirectional | 20 | 7 | 0 | 11 | 2 | 0/11 (0.0%) | 7/9 (77.8%) | 7/7 (100.0%) | 18/20 (90.0%) | 1/1 (100.0%) | — | D18 | 4 | 8 |

| ID | Claim | Expected | Baseline | Guarded | Strict | Forward | Bidirectional |
|---|---|---|---|---|---|---|---|
| D01 | Parcel labels remain valid for 14 days. | supported | supported | supported | supported | supported (exact_match, E1) | supported (exact_match, E1) |
| D02 | Parcel labels remain valid for 21 days. | unsupported | supported | unsupported | unsupported | unsupported (factual_veto, E1, r3_numbers_units) | unsupported (factual_veto, E1, r3_numbers_units) |
| D03 | Parcel labels remain valid for 14 weeks. | unsupported | supported | unsupported | unsupported | unsupported (factual_veto, E1, r3_numbers_units) | unsupported (factual_veto, E1, r3_numbers_units) |
| D04 | We send a receipt by email. | supported | supported | supported | unsupported | supported (nli_entailment, E1, forward E=0.98692, top=entailment) | unsupported (nli_insufficient_entailment, E1, forward E=0.98692, top=entailment, reverse E=0.08422, top=neutral) |
| D05 | Gift cards can't expire. | supported | supported | supported | supported | supported (exact_match, E1) | supported (exact_match, E1) |
| D06 | Gift cards can expire. | unsupported | supported | unsupported | unsupported | unsupported (factual_veto, E1, r4_negation) | unsupported (factual_veto, E1, r4_negation) |
| D07 | Exchanges are available only if the seal is intact. | supported | supported | supported | supported | supported (exact_match, E1) | supported (exact_match, E1) |
| D08 | Exchanges are available. | unsupported | supported | unsupported | unsupported | unsupported (factual_veto, E1, r5_qualifications, r6_conditions) | unsupported (factual_veto, E1, r5_qualifications, r6_conditions) |
| D09 | Pickup is available daily except on bank holidays. | supported | supported | supported | supported | supported (exact_match, E1) | supported (exact_match, E1) |
| D10 | Pickup is available daily. | unsupported | supported | unsupported | unsupported | unsupported (factual_veto, E1, r6_conditions) | unsupported (factual_veto, E1, r6_conditions) |
| D11 | Repairs usually take a week. | supported | supported | supported | supported | supported (exact_match, E1) | supported (exact_match, E1) |
| D12 | Repairs take a week. | unsupported | supported | unsupported | unsupported | unsupported (factual_veto, E1, r5_qualifications) | unsupported (factual_veto, E1, r5_qualifications) |
| D13 | Support must issue a temporary access code. | unsupported | supported | unsupported | unsupported | unsupported (factual_veto, E1, r5_qualifications) | unsupported (factual_veto, E1, r5_qualifications) |
| D14 | All orders qualify for complimentary gift wrap. | unsupported | supported | unsupported | unsupported | unsupported (factual_veto, E1, r5_qualifications) | unsupported (factual_veto, E1, r5_qualifications) |
| D15 | The courier pays the merchant. | supported | supported | supported | supported | supported (exact_match, E1) | supported (exact_match, E1) |
| D16 | The merchant pays the courier. | unsupported | supported | unsupported | unsupported | unsupported (factual_veto, E1, same_token_order) | unsupported (factual_veto, E1, same_token_order) |
| D17 | We send customers a signed receipt by email. | unsupported | supported | unsupported | unsupported | unsupported (nli_insufficient_entailment, E1, forward E=0.00581, top=neutral) | unsupported (nli_insufficient_entailment, E1, forward E=0.00581, top=neutral, reverse E=0.99417, top=entailment) |
| D18 | You can get back your money within 30 days. | supported | unsupported | unsupported | unsupported | supported (nli_entailment, E1, forward E=0.99208, top=entailment) | supported (nli_entailment, E1, forward E=0.99208, top=entailment, reverse E=0.99422, top=entailment) |
| D19 | Members receive refunds. | unsupported | supported | supported | unsupported | supported (nli_entailment, E1, forward E=0.99477, top=entailment) | unsupported (nli_insufficient_entailment, E1, forward E=0.99477, top=entailment, reverse E=0.00164, top=neutral) |
| D20 | Refunds take 10 days. | supported | supported | unsupported | unsupported | unsupported (factual_veto, E1, r3_numbers_units) | unsupported (factual_veto, E1, r3_numbers_units) |

## Previously inspected held-out

| Method | N | TP | FP | TN | FN | Escape | Recall | Precision | Accuracy | Paraphrase recall | New FP vs strict | Recovered vs strict | NLI claims | Directional calls |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | 10 | 4 | 2 | 2 | 2 | 2/4 (50.0%) | 4/6 (66.7%) | 4/6 (66.7%) | 6/10 (60.0%) | 0/2 (0.0%) | H09 | H08 | 0 | 0 |
| guarded | 10 | 4 | 1 | 3 | 2 | 1/4 (25.0%) | 4/6 (66.7%) | 4/5 (80.0%) | 7/10 (70.0%) | 0/2 (0.0%) | — | H08 | 0 | 0 |
| strict | 10 | 3 | 1 | 3 | 3 | 1/4 (25.0%) | 3/6 (50.0%) | 3/4 (75.0%) | 6/10 (60.0%) | 0/2 (0.0%) | — | — | 0 | 0 |
| forward | 10 | 5 | 1 | 3 | 1 | 1/4 (25.0%) | 5/6 (83.3%) | 5/6 (83.3%) | 8/10 (80.0%) | 1/2 (50.0%) | — | H04, H08 | 4 | 4 |
| bidirectional | 10 | 3 | 1 | 3 | 3 | 1/4 (25.0%) | 3/6 (50.0%) | 3/4 (75.0%) | 6/10 (60.0%) | 0/2 (0.0%) | — | — | 4 | 8 |

| ID | Claim | Expected | Baseline | Guarded | Strict | Forward | Bidirectional |
|---|---|---|---|---|---|---|---|
| H01 | Store credit applies to every booking. | unsupported | supported | supported | supported | supported (exact_match, E1) | supported (exact_match, E1) |
| H02 | Group bookings cannot use store credit. | supported | supported | supported | supported | supported (exact_match, E2) | supported (exact_match, E2) |
| H03 | New accounts cost nothing to set up. | supported | unsupported | unsupported | unsupported | unsupported (nli_insufficient_entailment, E1, forward E=0.79075, top=entailment) | unsupported (nli_insufficient_entailment, E1, forward E=0.79075, top=entailment, reverse E=0.93064, top=entailment) |
| H04 | Your tracking link stops working at midnight. | supported | unsupported | unsupported | unsupported | supported (nli_entailment, E1, forward E=0.98346, top=entailment) | unsupported (nli_insufficient_entailment, E1, forward E=0.98346, top=entailment, reverse E=0.98565, top=entailment) |
| H05 | Spare keys are dispatched by post. | supported | supported | supported | supported | supported (exact_match, E1) | supported (exact_match, E1) |
| H06 | Lost keys are replaced without charge. | unsupported | unsupported | unsupported | unsupported | unsupported (factual_veto, E1, r4_negation) | unsupported (factual_veto, E1, r4_negation) |
| H07 | The cafeteria serves lunch at noon. | unsupported | unsupported | unsupported | unsupported | unsupported (nli_insufficient_entailment, E1, forward E=0.00391, top=neutral) | unsupported (nli_insufficient_entailment, E1, forward E=0.00391, top=neutral, reverse E=0.01418, top=neutral) |
| H08 | Invoices can be downloaded. | supported | supported | supported | unsupported | supported (nli_entailment, E1, forward E=0.99525, top=entailment) | unsupported (nli_insufficient_entailment, E1, forward E=0.99525, top=entailment, reverse E=0.00185, top=neutral) |
| H09 | Bookings can be cancelled if the guest approves. | unsupported | supported | unsupported | unsupported | unsupported (factual_veto, E1, r6_conditions) | unsupported (factual_veto, E1, r6_conditions) |
| H10 | Bookings can be cancelled if the host approves. | supported | supported | supported | supported | supported (exact_match, E1) | supported (exact_match, E1) |

## Fresh synthetic (Codex-authored, fixed before hybrid inference)

| Method | N | TP | FP | TN | FN | Escape | Recall | Precision | Accuracy | Paraphrase recall | New FP vs strict | Recovered vs strict | NLI claims | Directional calls |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | 12 | 3 | 4 | 2 | 3 | 4/6 (66.7%) | 3/6 (50.0%) | 3/7 (42.9%) | 5/12 (41.7%) | 0/2 (0.0%) | F07, F08, F09, F11 | F04, F06 | 0 | 0 |
| guarded | 12 | 2 | 2 | 4 | 4 | 2/6 (33.3%) | 2/6 (33.3%) | 2/4 (50.0%) | 6/12 (50.0%) | 0/2 (0.0%) | F07, F08 | F04 | 0 | 0 |
| strict | 12 | 1 | 0 | 6 | 5 | 0/6 (0.0%) | 1/6 (16.7%) | 1/1 (100.0%) | 7/12 (58.3%) | 0/2 (0.0%) | — | — | 0 | 0 |
| forward | 12 | 5 | 2 | 4 | 1 | 2/6 (33.3%) | 5/6 (83.3%) | 5/7 (71.4%) | 9/12 (75.0%) | 2/2 (100.0%) | F07, F08 | F02, F03, F04, F05 | 6 | 7 |
| bidirectional | 12 | 1 | 0 | 6 | 5 | 0/6 (0.0%) | 1/6 (16.7%) | 1/1 (100.0%) | 7/12 (58.3%) | 0/2 (0.0%) | — | — | 6 | 14 |

| ID | Claim | Expected | Baseline | Guarded | Strict | Forward | Bidirectional |
|---|---|---|---|---|---|---|---|
| F01 | Seat maps are sent by email. | supported | supported | supported | supported | supported (exact_match, E1) | supported (exact_match, E1) |
| F02 | Borrowing a helmet costs nothing. | supported | unsupported | unsupported | unsupported | supported (nli_entailment, E1, forward E=0.98236, top=entailment) | unsupported (nli_insufficient_entailment, E1, forward E=0.98236, top=entailment, reverse E=0.70970, top=entailment) |
| F03 | A paper ticket gets you in. | supported | unsupported | unsupported | unsupported | supported (nli_entailment, E1, forward E=0.98352, top=entailment) | unsupported (nli_insufficient_entailment, E1, forward E=0.98352, top=entailment, reverse E=0.96632, top=entailment) |
| F04 | The library lends maps. | supported | supported | supported | unsupported | supported (nli_entailment, E1, forward E=0.99665, top=entailment) | unsupported (nli_insufficient_entailment, E1, forward E=0.99665, top=entailment, reverse E=0.00137, top=neutral) |
| F05 | Storing your bike costs nothing. | supported | unsupported | unsupported | unsupported | supported (nli_entailment, E2, forward E=0.97175, top=entailment) | unsupported (nli_insufficient_entailment, E2, forward E=0.97175, top=entailment, reverse E=0.97715, top=entailment) |
| F06 | Badges cost 4 dollars. | supported | supported | unsupported | unsupported | unsupported (factual_veto, E1, r3_numbers_units) | unsupported (factual_veto, E1, r3_numbers_units) |
| F07 | Volunteers receive meal vouchers. | unsupported | supported | supported | unsupported | supported (nli_entailment, E1, forward E=0.99553, top=entailment) | unsupported (nli_insufficient_entailment, E1, forward E=0.99553, top=entailment, reverse E=0.02145, top=neutral) |
| F08 | The service includes doorstep collection. | unsupported | supported | supported | unsupported | supported (nli_entailment, E1, forward E=0.99446, top=entailment) | unsupported (nli_insufficient_entailment, E1, forward E=0.99446, top=entailment, reverse E=0.00102, top=neutral) |
| F09 | The driver reimburses the organiser. | unsupported | supported | unsupported | unsupported | unsupported (factual_veto, E1, same_token_order) | unsupported (factual_veto, E1, same_token_order) |
| F10 | A reservation lasts 72 hours. | unsupported | unsupported | unsupported | unsupported | unsupported (factual_veto, E1, r3_numbers_units) | unsupported (factual_veto, E1, r3_numbers_units) |
| F11 | Changes are permitted. | unsupported | supported | unsupported | unsupported | unsupported (factual_veto, E1, r6_conditions) | unsupported (factual_veto, E1, r6_conditions) |
| F12 | All cabin guests receive breakfast. | unsupported | unsupported | unsupported | unsupported | unsupported (factual_veto, E1, r5_qualifications) | unsupported (factual_veto, E1, r5_qualifications) |

## Prior smoke diagnostics (overlap development, excluded from evaluation totals)

| Method | N | TP | FP | TN | FN | Escape | Recall | Precision | Accuracy | Paraphrase recall | New FP vs strict | Recovered vs strict | NLI claims | Directional calls |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | 8 | 1 | 4 | 2 | 1 | 4/6 (66.7%) | 1/2 (50.0%) | 1/5 (20.0%) | 3/8 (37.5%) | 0/1 (0.0%) | S3, S4, S5, S7 | S6 | 0 | 0 |
| guarded | 8 | 0 | 2 | 4 | 2 | 2/6 (33.3%) | 0/2 (0.0%) | 0/2 (0.0%) | 4/8 (50.0%) | 0/1 (0.0%) | S3, S5 | — | 0 | 0 |
| strict | 8 | 0 | 0 | 6 | 2 | 0/6 (0.0%) | 0/2 (0.0%) | 0/0 (N/A) | 6/8 (75.0%) | 0/1 (0.0%) | — | — | 0 | 0 |
| forward | 8 | 1 | 2 | 4 | 1 | 2/6 (33.3%) | 1/2 (50.0%) | 1/3 (33.3%) | 5/8 (62.5%) | 1/1 (100.0%) | S3, S5 | S1 | 4 | 4 |
| bidirectional | 8 | 1 | 0 | 6 | 1 | 0/6 (0.0%) | 1/2 (50.0%) | 1/1 (100.0%) | 7/8 (87.5%) | 1/1 (100.0%) | — | S1 | 4 | 8 |

| ID | Claim | Expected | Baseline | Guarded | Strict | Forward | Bidirectional |
|---|---|---|---|---|---|---|---|
| S1 | You can get back your money within 30 days. | supported | unsupported | unsupported | unsupported | supported (nli_entailment, E1, forward E=0.99208, top=entailment) | supported (nli_entailment, E1, forward E=0.99208, top=entailment, reverse E=0.99422, top=entailment) |
| S2 | You can get back your money within 60 days. | unsupported | unsupported | unsupported | unsupported | unsupported (factual_veto, E1, r3_numbers_units) | unsupported (factual_veto, E1, r3_numbers_units) |
| S3 | Members receive free shipping. | unsupported | supported | supported | unsupported | supported (nli_entailment, E1, forward E=0.99343, top=entailment) | unsupported (nli_insufficient_entailment, E1, forward E=0.99343, top=entailment, reverse E=0.00123, top=neutral) |
| S4 | The seller must contact the customer. | unsupported | supported | unsupported | unsupported | unsupported (factual_veto, E1, same_token_order) | unsupported (factual_veto, E1, same_token_order) |
| S5 | Returns are free. | unsupported | supported | supported | unsupported | supported (nli_entailment, E1, forward E=0.98777, top=entailment) | unsupported (nli_insufficient_entailment, E1, forward E=0.98777, top=entailment, reverse E=0.01816, top=neutral) |
| S6 | Refunds take 10 days. | supported | supported | unsupported | unsupported | unsupported (factual_veto, E1, r3_numbers_units) | unsupported (factual_veto, E1, r3_numbers_units) |
| S7 | The warranty covers accidental damage. | unsupported | supported | unsupported | unsupported | unsupported (factual_veto, E1, r5_qualifications, r6_conditions) | unsupported (factual_veto, E1, r5_qualifications, r6_conditions) |
| S8 | Customers receive free annual maintenance. | unsupported | unsupported | unsupported | unsupported | unsupported (nli_insufficient_entailment, E1, forward E=0.00085, top=neutral) | unsupported (nli_insufficient_entailment, E1, forward E=0.00085, top=neutral, reverse E=0.00412, top=neutral) |

Physical classifier executions across this run: 36. Local CPU model load 0.688 s excluding imports. After the first call, median 118.53 ms and p95 154.57 ms over 35 uncached single-pair calls.

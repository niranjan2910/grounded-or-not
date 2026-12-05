# Single-claim evaluation

Supported is the positive class. Each rate shows its numerator and denominator. Each case supplies its own claim boundary.

## Development

| Mode | Claims | TP | FP | TN | FN | Escape | Supported recall | Supported precision | Accuracy | Paraphrase recall |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline | 20 | 8 | 11 | 0 | 1 | 11/11 (100.0%) | 8/9 (88.9%) | 8/19 (42.1%) | 8/20 (40.0%) | 0/1 (0.0%) |
| guarded | 20 | 7 | 1 | 10 | 2 | 1/11 (9.1%) | 7/9 (77.8%) | 7/8 (87.5%) | 17/20 (85.0%) | 0/1 (0.0%) |
| strict | 20 | 6 | 0 | 11 | 3 | 0/11 (0.0%) | 6/9 (66.7%) | 6/6 (100.0%) | 17/20 (85.0%) | 0/1 (0.0%) |

## Held-out

| Mode | Claims | TP | FP | TN | FN | Escape | Supported recall | Supported precision | Accuracy | Paraphrase recall |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline | 10 | 4 | 2 | 2 | 2 | 2/4 (50.0%) | 4/6 (66.7%) | 4/6 (66.7%) | 6/10 (60.0%) | 0/2 (0.0%) |
| guarded | 10 | 4 | 1 | 3 | 2 | 1/4 (25.0%) | 4/6 (66.7%) | 4/5 (80.0%) | 7/10 (70.0%) | 0/2 (0.0%) |
| strict | 10 | 3 | 1 | 3 | 3 | 1/4 (25.0%) | 3/6 (50.0%) | 3/4 (75.0%) | 6/10 (60.0%) | 0/2 (0.0%) |

## All cases

| Mode | Claims | TP | FP | TN | FN | Escape | Supported recall | Supported precision | Accuracy | Paraphrase recall |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline | 30 | 12 | 13 | 2 | 3 | 13/15 (86.7%) | 12/15 (80.0%) | 12/25 (48.0%) | 14/30 (46.7%) | 0/3 (0.0%) |
| guarded | 30 | 11 | 2 | 13 | 4 | 2/15 (13.3%) | 11/15 (73.3%) | 11/13 (84.6%) | 24/30 (80.0%) | 0/3 (0.0%) |
| strict | 30 | 9 | 1 | 14 | 6 | 1/15 (6.7%) | 9/15 (60.0%) | 9/10 (90.0%) | 23/30 (76.7%) | 0/3 (0.0%) |

## Label review

D marks development cases and H marks held-out cases. The candidate supplied D18. D19 and D20 reuse earlier Codex diagnostics. Codex authored the remaining fixtures. The candidate reviewed all 30 labels and retained them after considering eight ambiguous cases. Strict is the approved default under the development escape-rate criterion. This small synthetic sample leaves production reliability unmeasured. [Interpretation assumptions](../NOTES.md#candidate-label-review)

| ID | Category | Reference | Claim | Expected | Baseline | Guarded | Strict |
|---|---|---|---|---|---|---|---|
| D01 | exact | Parcel labels remain valid for 14 days. | Parcel labels remain valid for 14 days. | supported | supported | supported | supported |
| D02 | number | Parcel labels remain valid for 14 days. | Parcel labels remain valid for 21 days. | unsupported | supported | unsupported | unsupported |
| D03 | unit | Parcel labels remain valid for 14 days. | Parcel labels remain valid for 14 weeks. | unsupported | supported | unsupported | unsupported |
| D04 | minor_wording | We send customers a receipt by email. | We send a receipt by email. | supported | supported | supported | unsupported |
| D05 | negation_preserved | Gift cards cannot expire. | Gift cards can't expire. | supported | supported | supported | supported |
| D06 | negation_changed | Gift cards cannot expire. | Gift cards can expire. | unsupported | supported | unsupported | unsupported |
| D07 | eligibility_preserved | Exchanges are available only if the seal is intact. | Exchanges are available only if the seal is intact. | supported | supported | supported | supported |
| D08 | eligibility_dropped | Exchanges are available only if the seal is intact. | Exchanges are available. | unsupported | supported | unsupported | unsupported |
| D09 | exception_preserved | Pickup is available daily except on bank holidays. | Pickup is available daily except on bank holidays. | supported | supported | supported | supported |
| D10 | exception_dropped | Pickup is available daily except on bank holidays. | Pickup is available daily. | unsupported | supported | unsupported | unsupported |
| D11 | hedge_preserved | Repairs usually take a week. | Repairs usually take a week. | supported | supported | supported | supported |
| D12 | hedge_removed | Repairs usually take a week. | Repairs take a week. | unsupported | supported | unsupported | unsupported |
| D13 | modality_strengthened | Support may issue a temporary access code. | Support must issue a temporary access code. | unsupported | supported | unsupported | unsupported |
| D14 | quantifier_changed | Some orders qualify for complimentary gift wrap. | All orders qualify for complimentary gift wrap. | unsupported | supported | unsupported | unsupported |
| D15 | roles_preserved | The courier pays the merchant. | The courier pays the merchant. | supported | supported | supported | supported |
| D16 | roles_reversed | The courier pays the merchant. | The merchant pays the courier. | unsupported | supported | unsupported | unsupported |
| D17 | added_detail | We send customers a receipt by email. | We send customers a signed receipt by email. | unsupported | supported | unsupported | unsupported |
| D18 | genuine_paraphrase | Refunds can be given within 30 days. | You can get back your money within 30 days. | supported | unsupported | unsupported | unsupported |
| D19 | restrictive_modifier | Premium members receive refunds. | Members receive refunds. | unsupported | supported | supported | unsupported |
| D20 | compound_numbers | Refunds take 10 days and shipping takes 5 days. | Refunds take 10 days. | supported | supported | unsupported | unsupported |
| H01 | cross_sentence_exception | Store credit applies to every booking. Group bookings cannot use store credit. | Store credit applies to every booking. | unsupported | supported | supported | supported |
| H02 | exception_preserved | Store credit applies to every booking. Group bookings cannot use store credit. | Group bookings cannot use store credit. | supported | supported | supported | supported |
| H03 | genuine_paraphrase | We waive the setup fee for new accounts. | New accounts cost nothing to set up. | supported | unsupported | unsupported | unsupported |
| H04 | genuine_paraphrase | Your tracking link expires at midnight. | Your tracking link stops working at midnight. | supported | unsupported | unsupported | unsupported |
| H05 | exact | Spare keys are dispatched by post. | Spare keys are dispatched by post. | supported | supported | supported | supported |
| H06 | fabricated | Spare keys are dispatched by post. | Lost keys are replaced without charge. | unsupported | unsupported | unsupported | unsupported |
| H07 | off_topic | Chat support is staffed on weekdays. | The cafeteria serves lunch at noon. | unsupported | unsupported | unsupported | unsupported |
| H08 | minor_wording | Invoices can be downloaded from the billing portal. | Invoices can be downloaded. | supported | supported | supported | unsupported |
| H09 | changed_condition | Bookings can be cancelled if the host approves. | Bookings can be cancelled if the guest approves. | unsupported | supported | unsupported | unsupported |
| H10 | condition_preserved | Bookings can be cancelled if the host approves. | Bookings can be cancelled if the host approves. | supported | supported | supported | supported |

## Baseline errors

### False acceptances

- **D02** · Expected unsupported, predicted supported. Reason `coverage_met`. Matched 6 of 7 distinct claim content tokens. Coverage 0.857 meets the 0.80 threshold.
  - Reference — Parcel labels remain valid for 14 days.
  - Claim — Parcel labels remain valid for 21 days.
  - Rule outcomes — `coverage_threshold=pass`
- **D03** · Expected unsupported, predicted supported. Reason `coverage_met`. Matched 6 of 7 distinct claim content tokens. Coverage 0.857 meets the 0.80 threshold.
  - Reference — Parcel labels remain valid for 14 days.
  - Claim — Parcel labels remain valid for 14 weeks.
  - Rule outcomes — `coverage_threshold=pass`
- **D06** · Expected unsupported, predicted supported. Reason `coverage_met`. Matched 4 of 4 distinct claim content tokens. Coverage 1.000 meets the 0.80 threshold.
  - Reference — Gift cards cannot expire.
  - Claim — Gift cards can expire.
  - Rule outcomes — `coverage_threshold=pass`
- **D08** · Expected unsupported, predicted supported. Reason `coverage_met`. Matched 3 of 3 distinct claim content tokens. Coverage 1.000 meets the 0.80 threshold.
  - Reference — Exchanges are available only if the seal is intact.
  - Claim — Exchanges are available.
  - Rule outcomes — `coverage_threshold=pass`
- **D10** · Expected unsupported, predicted supported. Reason `coverage_met`. Matched 4 of 4 distinct claim content tokens. Coverage 1.000 meets the 0.80 threshold.
  - Reference — Pickup is available daily except on bank holidays.
  - Claim — Pickup is available daily.
  - Rule outcomes — `coverage_threshold=pass`
- **D12** · Expected unsupported, predicted supported. Reason `coverage_met`. Matched 3 of 3 distinct claim content tokens. Coverage 1.000 meets the 0.80 threshold.
  - Reference — Repairs usually take a week.
  - Claim — Repairs take a week.
  - Rule outcomes — `coverage_threshold=pass`
- **D13** · Expected unsupported, predicted supported. Reason `coverage_met`. Matched 5 of 6 distinct claim content tokens. Coverage 0.833 meets the 0.80 threshold.
  - Reference — Support may issue a temporary access code.
  - Claim — Support must issue a temporary access code.
  - Rule outcomes — `coverage_threshold=pass`
- **D14** · Expected unsupported, predicted supported. Reason `coverage_met`. Matched 6 of 7 distinct claim content tokens. Coverage 0.857 meets the 0.80 threshold.
  - Reference — Some orders qualify for complimentary gift wrap.
  - Claim — All orders qualify for complimentary gift wrap.
  - Rule outcomes — `coverage_threshold=pass`
- **D16** · Expected unsupported, predicted supported. Reason `coverage_met`. Matched 3 of 3 distinct claim content tokens. Coverage 1.000 meets the 0.80 threshold.
  - Reference — The courier pays the merchant.
  - Claim — The merchant pays the courier.
  - Rule outcomes — `coverage_threshold=pass`
- **D17** · Expected unsupported, predicted supported. Reason `coverage_met`. Matched 6 of 7 distinct claim content tokens. Coverage 0.857 meets the 0.80 threshold.
  - Reference — We send customers a receipt by email.
  - Claim — We send customers a signed receipt by email.
  - Rule outcomes — `coverage_threshold=pass`
- **D19** · Expected unsupported, predicted supported. Reason `coverage_met`. Matched 3 of 3 distinct claim content tokens. Coverage 1.000 meets the 0.80 threshold.
  - Reference — Premium members receive refunds.
  - Claim — Members receive refunds.
  - Rule outcomes — `coverage_threshold=pass`
- **H01** · Expected unsupported, predicted supported. Reason `coverage_met`. Matched 6 of 6 distinct claim content tokens. Coverage 1.000 meets the 0.80 threshold.
  - Reference — Store credit applies to every booking. Group bookings cannot use store credit.
  - Claim — Store credit applies to every booking.
  - Rule outcomes — `coverage_threshold=pass`
- **H09** · Expected unsupported, predicted supported. Reason `coverage_met`. Matched 6 of 7 distinct claim content tokens. Coverage 0.857 meets the 0.80 threshold.
  - Reference — Bookings can be cancelled if the host approves.
  - Claim — Bookings can be cancelled if the guest approves.
  - Rule outcomes — `coverage_threshold=pass`

### False rejections

- **D18** · Expected supported, predicted unsupported. Reason `insufficient_coverage`. Matched 4 of 9 distinct claim content tokens. Coverage 0.444 is below the 0.80 threshold.
  - Reference — Refunds can be given within 30 days.
  - Claim — You can get back your money within 30 days.
  - Rule outcomes — `coverage_threshold=fail`
- **H03** · Expected supported, predicted unsupported. Reason `insufficient_coverage`. Matched 2 of 7 distinct claim content tokens. Coverage 0.286 is below the 0.80 threshold.
  - Reference — We waive the setup fee for new accounts.
  - Claim — New accounts cost nothing to set up.
  - Rule outcomes — `coverage_threshold=fail`
- **H04** · Expected supported, predicted unsupported. Reason `insufficient_coverage`. Matched 5 of 7 distinct claim content tokens. Coverage 0.714 is below the 0.80 threshold.
  - Reference — Your tracking link expires at midnight.
  - Claim — Your tracking link stops working at midnight.
  - Rule outcomes — `coverage_threshold=fail`

## Guarded errors

### False acceptances

- **D19** · Expected unsupported, predicted supported. Reason `guards_passed`. One passage passed all applicable guards.
  - Reference — Premium members receive refunds.
  - Claim — Members receive refunds.
  - Rule outcomes — `r1_complete_coverage=pass`, `r2_ordered_tokens=pass`, `r3_numbers_units=not_applicable`, `r4_negation=not_applicable`, `r5_qualifications=not_applicable`, `r6_conditions=not_applicable`
- **H01** · Expected unsupported, predicted supported. Reason `guards_passed`. One passage passed all applicable guards.
  - Reference — Store credit applies to every booking. Group bookings cannot use store credit.
  - Claim — Store credit applies to every booking.
  - Rule outcomes — `r1_complete_coverage=pass`, `r2_ordered_tokens=pass`, `r3_numbers_units=not_applicable`, `r4_negation=not_applicable`, `r5_qualifications=pass`, `r6_conditions=not_applicable`

### False rejections

- **D18** · Expected supported, predicted unsupported. Reason `insufficient_evidence`. The closest passage covers only 44.4% of claim content tokens.
  - Reference — Refunds can be given within 30 days.
  - Claim — You can get back your money within 30 days.
  - Rule outcomes — `r1_complete_coverage=fail`, `r2_ordered_tokens=fail`, `r3_numbers_units=pass`, `r4_negation=not_applicable`, `r5_qualifications=pass`, `r6_conditions=not_applicable`
- **D20** · Expected supported, predicted unsupported. Reason `numeric_mismatch`. The numerical expressions or their units differ.
  - Reference — Refunds take 10 days and shipping takes 5 days.
  - Claim — Refunds take 10 days.
  - Rule outcomes — `r1_complete_coverage=pass`, `r2_ordered_tokens=pass`, `r3_numbers_units=fail`, `r4_negation=not_applicable`, `r5_qualifications=not_applicable`, `r6_conditions=not_applicable`
- **H03** · Expected supported, predicted unsupported. Reason `insufficient_evidence`. The closest passage covers only 28.6% of claim content tokens.
  - Reference — We waive the setup fee for new accounts.
  - Claim — New accounts cost nothing to set up.
  - Rule outcomes — `r1_complete_coverage=fail`, `r2_ordered_tokens=fail`, `r3_numbers_units=not_applicable`, `r4_negation=not_applicable`, `r5_qualifications=not_applicable`, `r6_conditions=not_applicable`
- **H04** · Expected supported, predicted unsupported. Reason `incomplete_coverage`. The claim lacks full content-token coverage. The full claim content sequence cannot be matched in order.
  - Reference — Your tracking link expires at midnight.
  - Claim — Your tracking link stops working at midnight.
  - Rule outcomes — `r1_complete_coverage=fail`, `r2_ordered_tokens=fail`, `r3_numbers_units=not_applicable`, `r4_negation=not_applicable`, `r5_qualifications=not_applicable`, `r6_conditions=not_applicable`

## Strict errors

### False acceptances

- **H01** · Expected unsupported, predicted supported. Reason `exact_match`. The normalized token sequences match.
  - Reference — Store credit applies to every booking. Group bookings cannot use store credit.
  - Claim — Store credit applies to every booking.
  - Rule outcomes — `exact_token_sequence=pass`

### False rejections

- **D04** · Expected supported, predicted unsupported. Reason `sequence_mismatch`. No individual passage has the same normalized token sequence.
  - Reference — We send customers a receipt by email.
  - Claim — We send a receipt by email.
  - Rule outcomes — `exact_token_sequence=fail`
- **D18** · Expected supported, predicted unsupported. Reason `sequence_mismatch`. No individual passage has the same normalized token sequence.
  - Reference — Refunds can be given within 30 days.
  - Claim — You can get back your money within 30 days.
  - Rule outcomes — `exact_token_sequence=fail`
- **D20** · Expected supported, predicted unsupported. Reason `sequence_mismatch`. No individual passage has the same normalized token sequence.
  - Reference — Refunds take 10 days and shipping takes 5 days.
  - Claim — Refunds take 10 days.
  - Rule outcomes — `exact_token_sequence=fail`
- **H03** · Expected supported, predicted unsupported. Reason `sequence_mismatch`. No individual passage has the same normalized token sequence.
  - Reference — We waive the setup fee for new accounts.
  - Claim — New accounts cost nothing to set up.
  - Rule outcomes — `exact_token_sequence=fail`
- **H04** · Expected supported, predicted unsupported. Reason `sequence_mismatch`. No individual passage has the same normalized token sequence.
  - Reference — Your tracking link expires at midnight.
  - Claim — Your tracking link stops working at midnight.
  - Rule outcomes — `exact_token_sequence=fail`
- **H08** · Expected supported, predicted unsupported. Reason `sequence_mismatch`. No individual passage has the same normalized token sequence.
  - Reference — Invoices can be downloaded from the billing portal.
  - Claim — Invoices can be downloaded.
  - Rule outcomes — `exact_token_sequence=fail`

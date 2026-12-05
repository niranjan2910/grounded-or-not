# Grounded or Not

Check which claims in an AI answer a short English policy supports. Each claim gets a verdict, a reason and, where available, a citation from the reference. An unsupported verdict means the selected method could not establish support.

## Quick start

From the repository root with Python 3.12, run the default demo in one command. Strict mode uses only the standard library and requires no installation or model download.

```sh
python -m groundcheck --demo
```

The JSON output includes the policy, the three original answers, their expected labels and the actual decisions. [Warranty examples](examples/examples.json)

| Example | What the answer says | Strict claim verdicts | Overall |
| --- | --- | --- | --- |
| 1 | Gives the 24-month warranty, Open Box Delivery restriction and original-bill requirement | supported, supported, supported | supported |
| 2 | Changes the warranty to 12 months, denies accidental-damage coverage and promises free maintenance | unsupported, unsupported, unsupported | unsupported |
| 3 | Gives the correct warranty and bill requirement, changes the deadline to 15 days and promises 24/7 support | supported, unsupported, supported, unsupported | mixed |

## Check your own answer

```sh
python -m groundcheck --reference policy.txt --answer answer.txt
python -m groundcheck --reference policy.txt --answer answer.txt --mode guarded
```

Supply UTF-8 files. The CLI prints JSON to standard output. Read `overall_verdict`, then inspect each item in `claims` for the original text, verdict, evidence ID and text, coverage, reason and rule outcomes. Rejected claims may cite the closest passage. An empty extraction yields `no_claims`. Completed checks exit with status 0, including unsupported answers. Invalid input exits with status 2.

In Python, import `check_answer(reference, answer)` or `verify_claim(reference, claim)` from `groundcheck`. Both return dictionaries and accept a `mode` keyword. Strict compares full normalized token sequences. Baseline accepts claim-token coverage of at least 0.8. Guarded checks six lexical and factual rules. All three run without ML dependencies.

## Tests and optional local NLI

Development was tested on Python 3.12.10. To run the ordinary offline suite, create and activate a virtual environment, then install the test dependency.

```sh
python -m venv .venv
```

Activate with `.\.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` on macOS or Linux. Run the remaining commands with that environment's Python.

```sh
python -m pip install -r requirements-dev.txt
python -m pytest
python evaluate.py
```

For local CPU inference, install the optional dependencies and prepare the pinned public model. The first smoke run downloads weights into the ignored `.nli-cache/` directory. Subsequent verification uses the local snapshot. Both hybrids bypass exact matches and apply factual safeguards before inference.

```sh
python -m pip install -r requirements-nli.txt
python experiments/nli_smoke.py
python -m groundcheck --demo --mode hybrid --strategy forward
python -m groundcheck --demo --mode hybrid --strategy bidirectional
python -m pytest experiments/integration_nli.py
python evaluate.py --hybrid
```

## Measured performance

Counts pool the 20 development, 10 previously inspected held-out and 12 fresh synthetic claims. The candidate reviewed all 42 labels. The 12 fresh labels were fixed before hybrid inference. Threshold selection used development cases only. The eight overlapping smoke diagnostics and the three mandatory answers (ten claims) are separate from these totals.

| Mode | Unsupported claims accepted | Supported claims recovered | Correct claim verdicts | Tagged paraphrases recovered |
| --- | ---: | ---: | ---: | ---: |
| Baseline, 0.8 | 17/21 | 15/21 | 19/42 | 0/5 |
| Guarded | 4/21 | 13/21 | 30/42 | 0/5 |
| Strict (default) | 1/21 | 10/21 | 30/42 | 0/5 |
| Forward hybrid, 0.95 | 4/21 | 18/21 | 35/42 | 4/5 |
| Bidirectional hybrid, 0.99 | 1/21 | 11/21 | 31/42 | 1/5 |

Strict had the lowest deterministic development escape rate (0/11). Forward recovered more paraphrases but accepted additional eligibility and geographic generalizations. These small synthetic samples leave production performance unmeasured. [Deterministic results](eval/RESULTS.md) · [Hybrid results by split and case](eval/HYBRID_RESULTS.md) · [Raw model diagnostics](experiments/NLI_SMOKE.md)

## Main limitations

All five approaches missed a store-credit exception in a later sentence. Sentence splitting is heuristic, and compound claims can stay together. Strict rejects valid rewordings. Guarded can drop restrictive adjectives and reject valid partial numerical summaries. Reverse entailment can also reject a valid summary when it omits an independent fact. NLI scores are uncalibrated for factual grounding. [Design and rule details](DESIGN.md) · [Engineering decisions and contributions](NOTES.md)

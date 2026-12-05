"""Optional hybrid experiment. Selection is completed before scoring other splits."""

from pathlib import Path
from statistics import median, quantiles
from time import perf_counter

from evaluate import confusion_matrix, format_rate, load_cases
from groundcheck import verify_claim
from groundcheck.hybrid import STRATEGIES
from groundcheck.nli import MODEL, REVISION, local_scorer


THRESHOLDS = (0.50, 0.70, 0.80, 0.90, 0.95, 0.99)


class ScoreCache:
    def __init__(self):
        self.scores = {}
        self.times_ms = []

    def __call__(self, premise, hypothesis):
        key = (premise, hypothesis)
        if key not in self.scores:
            scorer = local_scorer()
            start = perf_counter()
            self.scores[key] = scorer(premise, hypothesis)
            self.times_ms.append(1000 * (perf_counter() - start))
        return self.scores[key]


def predict(cases, mode, **options):
    return [verify_claim(c["reference"], c["claim"], mode=mode, **options) for c in cases]


def summarize(cases, rows, strict):
    records = list(zip(cases, rows, strict, strict=True))
    counts = confusion_matrix((c["expected"], r["verdict"]) for c, r, _ in records)
    paraphrases = confusion_matrix((c["expected"], r["verdict"]) for c, r, _ in records
                                   if c["category"] == "genuine_paraphrase")
    newly_accepted = [c for c, r, s in records if r["verdict"] == "supported" and s["verdict"] == "unsupported"]
    new_fp = [c["id"] for c in newly_accepted if c["expected"] == "unsupported"]
    recovered = [c["id"] for c in newly_accepted if c["expected"] == "supported"]
    calls = [r.get("nli_calls", 0) for r in rows]
    fields = [counts.total, counts.tp, counts.fp, counts.tn, counts.fn,
              *(format_rate(*v) for v in counts.rates().values()),
              format_rate(*paraphrases.rates()["Supported recall"]),
              ", ".join(new_fp) or "—", ", ".join(recovered) or "—", sum(n > 0 for n in calls), sum(calls)]
    return (counts.fp, len(new_fp), -counts.tp), " | ".join(map(str, fields))


def header():
    print("| Method | N | TP | FP | TN | FN | Escape | Recall | Precision | Accuracy | Paraphrase recall | New FP vs strict | Recovered vs strict | NLI claims | Directional calls |")
    print("|---|" + "---|" * 14)


def decision_detail(row):
    detail = [row["reason_code"], row["evidence_id"] or "—"]
    for direction in ("forward", "reverse"):
        scores = row[direction + "_scores"]
        if scores is not None:
            top = max(scores, key=scores.get)
            detail.append(f"{direction} E={scores['entailment']:.5f}, top={top}")
    if row["reason_code"] == "factual_veto":
        detail.extend(rule for rule, status in row["rule_outcomes"].items() if status == "fail")
    return ", ".join(detail)


def run_split(title, cases, chosen, cache):
    print(f"\n## {title}\n")
    header()
    strict = predict(cases, "strict")
    results = {}
    for mode in ("baseline", "guarded", "strict", *STRATEGIES):
        if mode in chosen:
            rows = predict(cases, "hybrid", strategy=mode, threshold=chosen[mode], scorer=cache)
        else:
            rows = strict if mode == "strict" else predict(cases, mode)
        results[mode] = rows
        _, summary = summarize(cases, rows, strict)
        print(f"| {mode} | {summary} |")
    print("\n| ID | Claim | Expected | Baseline | Guarded | Strict | Forward | Bidirectional |")
    print("|---|---|---|---|---|---|---|---|")
    for index, c in enumerate(cases):
        fields = []
        for mode, rows in results.items():
            row = rows[index]
            value = row["verdict"]
            if mode in chosen:
                value += f" ({decision_detail(row)})"
            fields.append(value)
        print(f"| {c['id']} | {c['claim']} | {c['expected']} | " + " | ".join(fields) + " |")


def hybrid_report(cases, dev_only=False):
    dev = [c for c in cases if c["split"] == "dev"]
    strict = predict(dev, "strict")
    cache = ScoreCache()
    print("# Hybrid CPU evaluation\n")
    print(f"Model `{MODEL}`, revision `{REVISION}`. All calls score one ordered pair. "
          "Reported per-method calls are the requests needed without memoization. "
          "Actual classifier executions are counted separately below.\n")
    print("## Development sweep\n")
    header()
    ranking = {}
    chosen = {}
    for strategy in STRATEGIES:
        for threshold in THRESHOLDS:
            rows = predict(dev, "hybrid", strategy=strategy, threshold=threshold, scorer=cache)
            key, summary = summarize(dev, rows, strict)
            # Lexicographic policy, declared before inspecting the remaining splits.
            ranking[strategy, threshold] = (*key, STRATEGIES.index(strategy), -threshold)
            print(f"| {strategy} {threshold:.2f} | {summary} |")
        chosen[strategy] = min(THRESHOLDS, key=lambda t: ranking[strategy, t])
    winner, _ = min(ranking, key=ranking.get)
    print(f"\nDevelopment selection: **{winner} at {chosen[winner]:.2f}**. "
          f"Per-strategy thresholds: forward {chosen['forward']:.2f}, bidirectional {chosen['bidirectional']:.2f}. "
          "Minimize FP, then new FP versus strict, then maximize TP, then prefer fewer directions and the higher tested threshold.")
    run_split("Development", dev, chosen, cache)
    if not dev_only:
        run_split("Previously inspected held-out", [c for c in cases if c["split"] == "heldout"], chosen, cache)
        fresh = load_cases(Path(__file__).with_name("fresh_hybrid.jsonl"), splits=("fresh",))
        run_split("Fresh synthetic (Codex-authored, fixed before hybrid inference)", fresh, chosen, cache)
        from experiments.nli_smoke import CASES
        smoke = [dict(id=f"S{i}", reference=ref, claim=claim, expected=label,
                      category="genuine_paraphrase" if i == 1 else "diagnostic")
                 for i, (ref, claim, label) in enumerate(CASES, 1)]
        run_split("Prior smoke diagnostics (overlap development, excluded from evaluation totals)", smoke, chosen, cache)
    warm = cache.times_ms[1:]
    print(f"\nPhysical classifier executions across this run: {len(cache.times_ms)}. "
          f"Local CPU model load {local_scorer().load_seconds:.3f} s excluding imports. "
          f"After the first call, median {median(warm):.2f} ms and "
          f"p95 {quantiles(warm, n=100, method='inclusive')[94]:.2f} ms over {len(warm)} uncached single-pair calls.")

"""Evaluate labelled, pre-segmented claims and print a Markdown report."""

import argparse
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
import json
from pathlib import Path

from groundcheck import verify_claim


CASES_PATH = Path(__file__).resolve().parent / "eval" / "cases.jsonl"
MODES = ("baseline", "guarded", "strict")
LABELS = {"supported", "unsupported"}
SPLITS = ("dev", "heldout")


def load_cases(path: Path, *, splits=SPLITS) -> list[dict]:
    cases = []
    ids = set()
    required = ("id", "split", "category", "reference", "claim", "expected", "source")
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        try:
            case = json.loads(line)
            if not isinstance(case, dict) or any(
                not isinstance(case.get(key), str) or not case[key].strip() for key in required
            ):
                raise ValueError("each required case field must be a nonempty string")
            if case["id"] in ids or case["expected"] not in LABELS or case["split"] not in splits:
                raise ValueError("duplicate ID, invalid label or unknown split")
        except ValueError as error:
            raise ValueError(f"{path.name} line {line_number}: {error}") from error
        cases.append(case)
        ids.add(case["id"])
    if not cases:
        raise ValueError("No labelled cases found.")
    return cases


@dataclass(frozen=True)
class Counts:
    tp: int
    fp: int
    tn: int
    fn: int

    @property
    def total(self) -> int:
        return self.tp + self.fp + self.tn + self.fn

    def rates(self) -> dict[str, tuple[int, int]]:
        return {
            "Escape": (self.fp, self.fp + self.tn),
            "Supported recall": (self.tp, self.tp + self.fn),
            "Supported precision": (self.tp, self.tp + self.fp),
            "Accuracy": (self.tp + self.tn, self.total),
        }


def confusion_matrix(pairs: Iterable[tuple[str, str]]) -> Counts:
    counts = Counter()
    for expected, predicted in pairs:
        if expected not in LABELS or predicted not in LABELS:
            raise ValueError(f"Invalid expected or predicted verdict: {expected!r}, {predicted!r}")
        counts[expected, predicted] += 1
    return Counts(
        counts["supported", "supported"], counts["unsupported", "supported"],
        counts["unsupported", "unsupported"], counts["supported", "unsupported"],
    )


def format_rate(numerator: int, denominator: int) -> str:
    percent = f"{numerator / denominator:.1%}" if denominator else "N/A"
    return f"{numerator}/{denominator} ({percent})"


def print_metrics(cases: list[dict], predictions: dict) -> None:
    print("| Mode | Claims | TP | FP | TN | FN | Escape | Supported recall | Supported precision | Accuracy | Paraphrase recall |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for mode in MODES:
        def pairs(rows):
            return ((c["expected"], predictions[c["id"]][mode]["verdict"]) for c in rows)

        counts = confusion_matrix(pairs(cases))
        paraphrases = confusion_matrix(pairs(c for c in cases if c["category"] == "genuine_paraphrase"))
        rates = [format_rate(*rate) for rate in counts.rates().values()]
        rates.append(format_rate(*paraphrases.rates()["Supported recall"]))
        print(f"| {mode} | {counts.total} | {counts.tp} | {counts.fp} | {counts.tn} | {counts.fn} | "
              + " | ".join(rates) + " |")
    print()


def report(cases: list[dict]) -> None:
    predictions = {
        c["id"]: {mode: verify_claim(c["reference"], c["claim"], mode=mode) for mode in MODES}
        for c in cases
    }
    print("# Single-claim evaluation\n")
    print("Supported is the positive class. Each rate shows its numerator and denominator. "
          "Each case supplies its own claim boundary.\n")
    for split in SPLITS:
        subset = [c for c in cases if c["split"] == split]
        if subset:
            print(f"## {'Development' if split == 'dev' else 'Held-out'}\n")
            print_metrics(subset, predictions)
    if len({c["split"] for c in cases}) > 1:
        print("## All cases\n")
        print_metrics(cases, predictions)

    print("## Label review\n")
    print("D marks development cases and H marks held-out cases. The candidate supplied D18. "
          "D19 and D20 reuse earlier Codex diagnostics. Codex authored the remaining fixtures. "
          "The candidate reviewed all 30 labels and retained them after considering eight ambiguous cases. "
          "Strict is the approved default under the development escape-rate criterion. "
          "This small synthetic sample leaves production reliability unmeasured. "
          "[Interpretation assumptions](../NOTES.md#candidate-label-review)\n")
    print("| ID | Category | Reference | Claim | Expected | Baseline | Guarded | Strict |")
    print("|---|---|---|---|---|---|---|---|")
    for c in cases:
        cells = [c["id"], c["category"], c["reference"], c["claim"], c["expected"]]
        cells.extend(predictions[c["id"]][mode]["verdict"] for mode in MODES)
        print("| " + " | ".join(cell.replace("|", "\\|").replace("\n", "<br>") for cell in cells) + " |")

    for mode in MODES:
        print(f"\n## {mode.capitalize()} errors")
        for expected, heading in (("unsupported", "False acceptances"), ("supported", "False rejections")):
            print(f"\n### {heading}\n")
            errors = [c for c in cases if c["expected"] == expected and predictions[c["id"]][mode]["verdict"] != expected]
            if not errors:
                print("None.")
            for c in errors:
                result = predictions[c["id"]][mode]
                print(f"- **{c['id']}** · Expected {expected}, predicted {result['verdict']}. "
                      f"Reason `{result['reason_code']}`. {result['reason']}")
                print(f"  - Reference — {c['reference']}")
                print(f"  - Claim — {c['claim']}")
                print("  - Rule outcomes — " + ", ".join(
                    f"`{rule}={status}`" for rule, status in result["rule_outcomes"].items()
                ))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=SPLITS, help="limit the report to one preassigned split")
    parser.add_argument("--hybrid", action="store_true", help="run the optional real-model comparison; select on dev first")
    args = parser.parse_args()
    cases = load_cases(CASES_PATH)
    if args.hybrid:
        from eval.hybrid_report import hybrid_report
        from groundcheck.nli import NLIUnavailable
        if args.split == "heldout":
            parser.error("Hybrid comparison requires development selection first. Run --hybrid for all splits.")
        try:
            hybrid_report(cases, dev_only=args.split == "dev")
        except NLIUnavailable as error:
            parser.error(str(error))
        return
    report([case for case in cases if not args.split or case["split"] == args.split])


if __name__ == "__main__":
    main()

"""Run the bundled examples or check a pair of UTF-8 text files."""

import argparse
import json
from pathlib import Path

from .checker import DEFAULT_MODE, MODES, check_answer
from .hybrid import STRATEGIES
from .nli import NLIUnavailable


def run_demo(mode: str, **options) -> dict:
    path = Path(__file__).resolve().parents[1] / "examples" / "examples.json"
    fixture = json.loads(path.read_text(encoding="utf-8"))
    reference = fixture["reference"]
    examples = []
    for example in fixture["examples"]:
        result = check_answer(reference, example["answer"], mode=mode, **options)
        examples.append({**example, "result": result})
    return {"method": mode, "reference": reference, "examples": examples}


def main() -> None:
    parser = argparse.ArgumentParser(description="Check answer claims against a reference.")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--demo", action="store_true", help="run the three bundled examples")
    source.add_argument("--reference", type=Path, help="UTF-8 reference file")
    parser.add_argument("--answer", type=Path, help="UTF-8 answer file (requires --reference)")
    parser.add_argument("--mode", choices=MODES, default=DEFAULT_MODE, help="verification mode (default: %(default)s)")
    parser.add_argument("--strategy", choices=STRATEGIES, help="required NLI direction(s) in hybrid mode")
    parser.add_argument("--threshold", type=float, help="minimum entailment score in hybrid mode")
    args = parser.parse_args()
    options = {k: v for k, v in vars(args).items() if k in ("strategy", "threshold") and v is not None}
    if options and args.mode != "hybrid":
        parser.error("--strategy and --threshold require --mode hybrid")
    if args.demo and args.answer is not None:
        parser.error("--answer cannot be combined with --demo")
    if args.reference is not None and args.answer is None:
        parser.error("--reference requires --answer")
    try:
        if args.demo:
            result = run_demo(args.mode, **options)
        else:
            reference = args.reference.read_text(encoding="utf-8-sig")
            answer = args.answer.read_text(encoding="utf-8-sig")
            result = check_answer(reference, answer, mode=args.mode, **options)
    except (OSError, ValueError, NLIUnavailable) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

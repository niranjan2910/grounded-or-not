"""Standalone CPU experiment. Run with the project's optional NLI environment."""

import os
import platform
import statistics
from importlib.metadata import version
from pathlib import Path
from time import perf_counter
import sys

if __name__ == "__main__" and not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from groundcheck.nli import CACHE, FILES, MODEL, REVISION, LocalNLI
CASES = (
    ("Refunds can be given within 30 days.", "You can get back your money within 30 days.", "supported"),
    ("Refunds can be given within 30 days.", "You can get back your money within 60 days.", "unsupported"),
    ("Premium members receive free shipping.", "Members receive free shipping.", "unsupported"),
    ("The customer must contact the seller.", "The seller must contact the customer.", "unsupported"),
    ("In the U.S. returns are free.", "Returns are free.", "unsupported"),
    ("Refunds take 10 days and shipping takes 5 days.", "Refunds take 10 days.", "supported"),
    ("The warranty covers accidental damage only during Open Box Delivery.",
     "The warranty covers accidental damage.", "unsupported"),
    ("Customer support is available from Monday to Saturday.",
     "Customers receive free annual maintenance.", "unsupported"),
)


def main() -> None:
    os.environ.setdefault("HF_HOME", str(CACHE / "hub-home"))
    os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
    from huggingface_hub import snapshot_download
    import torch

    snapshot = CACHE / REVISION
    if not all((snapshot / name).is_file() for name in FILES):
        snapshot_download(MODEL, revision=REVISION, local_dir=snapshot, allow_patterns=list(FILES), token=False)

    scorer = LocalNLI()
    model = scorer.model
    load_seconds = scorer.load_seconds
    labels = model.model.config.id2label
    assert labels == {0: "contradiction", 1: "entailment", 2: "neutral"}
    assert model.model.config.label2id == {label: i for i, label in labels.items()}
    assert all(p.device.type == "cpu" for p in model.model.parameters())
    def scores(pair):
        return list(scorer(*pair).values())

    # Confirm the CrossEncoder returns raw logits before our one output softmax.
    first = CASES[0][:2]
    tokens = model.tokenizer(*first, return_tensors="pt")
    with torch.inference_mode():
        torch.testing.assert_close(scorer.logits(first), model.model(**tokens).logits, atol=1e-5, rtol=1e-5)

    pairs = [pair for ref, claim, _ in CASES for pair in ((ref, claim), (claim, ref))]
    measured = [scores(pair) for pair in pairs]  # Warm each input before timing.
    times = []
    for _ in range(5):
        for pair in pairs:
            start = perf_counter()
            scores(pair)
            times.append(1000 * (perf_counter() - start))

    print("# Local NLI smoke results\n")
    print(f"Model `{MODEL}`, revision `{REVISION}`.\n")
    print(f"{platform.system()} {platform.machine()}, Python {platform.python_version()}, "
          f"{os.cpu_count()} logical CPUs, {torch.get_num_threads()} PyTorch intra-op threads, "
          f"weights {next(model.model.parameters()).dtype}, device CPU.\n")
    packages = ("sentence-transformers", "transformers", "torch", "sentencepiece", "tokenizers",
                "huggingface-hub", "safetensors", "numpy", "scikit-learn", "scipy")
    print("Installed libraries — " + ", ".join(f"{p} {version(p)}" for p in packages) + ".\n")
    print("Verified classifier mapping — 0 contradiction, 1 entailment, 2 neutral. "
          "Identity activation and disabled prediction softmax returned raw logits matching a direct forward pass. "
          "One class-wise softmax produced the reported probabilities.\n")
    print(f"Local model and tokenizer load {load_seconds:.3f} s, excluding imports, downloads and inference. "
          f"Warm latency, one ordered pair per call, median {statistics.median(times):.2f} ms, "
          f"p95 {statistics.quantiles(times, n=100, method='inclusive')[94]:.2f} ms "
          f"over {len(times)} calls. Includes tokenization, model execution, softmax and conversion to a list.\n")
    print("| Case | Reference | Claim | Expected forward support |")
    print("|---|---|---|---|")
    for i, (ref, claim, expected) in enumerate(CASES, 1):
        print(f"| {i} | {ref} | {claim} | {expected} |")
    print("\nForward uses the reference as premise. Reverse uses the claim as premise. "
          "The expected labels above apply only to forward grounding.\n")
    print("| Case | Direction | Entailment | Contradiction | Neutral | Highest class |")
    print("|---|---|---:|---:|---:|---|")
    for i, probabilities in enumerate(measured):
        assert abs(sum(probabilities) - 1) < 1e-6
        best = labels[max(labels, key=probabilities.__getitem__)]
        contradiction, entailment, neutral = probabilities
        direction = "reverse" if i % 2 else "forward"
        print(f"| {1+i//2} | {direction} | {entailment:.8f} | {contradiction:.8f} | {neutral:.8f} | {best} |")


if __name__ == "__main__":
    main()

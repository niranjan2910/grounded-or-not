"""Offline, optional CPU cross-encoder. Importing this module requires only Python."""

from functools import lru_cache
import os
from pathlib import Path
from time import perf_counter

MODEL = "cross-encoder/nli-deberta-v3-xsmall"
REVISION = "a150876415327c80daeff35ca6f68f5ed8cf5c24"
CACHE = Path(__file__).resolve().parents[1] / ".nli-cache"
FILES = ("config.json", "model.safetensors", "tokenizer.json", "tokenizer_config.json",
         "special_tokens_map.json", "added_tokens.json", "spm.model")
LABELS = {0: "contradiction", 1: "entailment", 2: "neutral"}


class NLIUnavailable(RuntimeError):
    """A requested semantic comparison could not be executed."""


class LocalNLI:
    def __init__(self):
        try:
            import torch
            from sentence_transformers import CrossEncoder
        except (ImportError, OSError, RuntimeError) as exc:
            raise NLIUnavailable("Install optional dependencies with python -m pip install -r requirements-nli.txt.") from exc
        snapshot = CACHE / REVISION
        if not all((snapshot / name).is_file() for name in FILES):
            raise NLIUnavailable("Missing local NLI snapshot. Run python experiments/nli_smoke.py to prepare it.")
        torch.set_num_threads(min(4, os.cpu_count() or 1))
        start = perf_counter()
        try:
            self.model = CrossEncoder(str(snapshot), device="cpu", local_files_only=True,
                                      model_kwargs={"use_safetensors": True})
            self.model.model.eval()
            config = self.model.model.config
            if config.id2label != LABELS or config.label2id != {v: k for k, v in LABELS.items()}:
                raise ValueError("Unexpected NLI classifier labels")
        except Exception as exc:
            raise NLIUnavailable(f"Cannot load pinned NLI model ({type(exc).__name__}). "
                                 "Check requirements-nli.txt and restore the pinned local snapshot.") from exc
        self.load_seconds = perf_counter() - start
        self.identity = torch.nn.Identity()

    def logits(self, pair):
        return self.model.predict([pair], activation_fn=self.identity, apply_softmax=False, batch_size=1,
                                  show_progress_bar=False, convert_to_tensor=True)

    def __call__(self, premise: str, hypothesis: str) -> dict[str, float]:
        probabilities = self.logits((premise, hypothesis)).softmax(dim=-1)[0].tolist()
        return {label: probabilities[i] for i, label in LABELS.items()}


@lru_cache(maxsize=1)
def local_scorer() -> LocalNLI:
    return LocalNLI()

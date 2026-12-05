"""Small, deterministic text heuristics for short English policy documents."""

from dataclasses import dataclass
import re
import unicodedata


@dataclass(frozen=True)
class Passage:
    id: str
    text: str


_BULLET = re.compile(r"^(?:[-*•](?:[ \t]+|$)|\d+\)(?:[ \t]+|$)|\d+\.[ \t]+)")
_END = re.compile(r"""[.!?]+["'”’)\]]*(?=\s|$)""")
_ABBREVIATIONS = ("e.g.", "i.e.", "mr.", "mrs.", "ms.", "dr.", "vs.")
_DOTTED_INITIALISM = re.compile(r"(?<!\w)(?:[A-Za-z]\.){2,}$")
_LOCATION_LEAD = re.compile(r"(?:only\s+)?(?:in|within|outside|across|throughout)\s+(?:the\s+)?", re.I)
_FAQ_LABEL = re.compile(r"^(question|answer|q|a)\s*:\s*", re.IGNORECASE)
_QUESTION_END = re.compile(r"""\?[.!?]*["'”’)\]]*$""")
_QUOTES = str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"', "−": "-"})
_TOKEN = re.compile(
    r"\d+(?:[.,:]\d+)*|\.\d+|!=|[^\W\d_]+(?:'[^\W\d_]+)*|[^\w\s.,!?;:\"'“”()]|_"
)
_LEXICAL = re.compile(r"[^\W_]")
_ARTICLES = {"a", "an", "the"}
# Expand only unambiguous forms. For example, 'd could mean had or would.
_CONTRACTIONS = {
    "can't": ("can", "not"), "cannot": ("can", "not"),
    "won't": ("will", "not"), "shan't": ("shall", "not"),
    "don't": ("do", "not"), "doesn't": ("does", "not"), "didn't": ("did", "not"),
    "isn't": ("is", "not"), "aren't": ("are", "not"), "wasn't": ("was", "not"),
    "weren't": ("were", "not"), "hasn't": ("has", "not"), "haven't": ("have", "not"),
    "hadn't": ("had", "not"), "couldn't": ("could", "not"),
    "wouldn't": ("would", "not"), "shouldn't": ("should", "not"),
    "mustn't": ("must", "not"), "needn't": ("need", "not"),
    "you're": ("you", "are"), "we're": ("we", "are"), "they're": ("they", "are"),
    "i'm": ("i", "am"),
}


def normalized_tokens(text: str) -> tuple[str, ...]:
    normalized = unicodedata.normalize("NFC", text).translate(_QUOTES).casefold()
    return tuple(
        part
        for token in _TOKEN.findall(normalized)
        for part in _CONTRACTIONS.get(token, (token,))
    )


def content_tokens(tokens: tuple[str, ...]) -> set[str]:
    return set(tokens).difference(_ARTICLES)


def content_sequence(tokens: tuple[str, ...]) -> tuple[str, ...]:
    """Use the same article filter as retrieval, retaining order and duplicates."""
    return tuple(token for token in tokens if token not in _ARTICLES)


def has_lexical_content(text: str) -> bool:
    """Require a letter or number outside a list marker. A bare '30.' is a number."""
    return any(_LEXICAL.search(_BULLET.sub("", line.strip(), count=1)) for line in text.splitlines())


def evidence_statement(text: str) -> str | None:
    """Keep source text for display, but use only an FAQ answer's body for comparison."""
    label = _FAQ_LABEL.match(text)
    if label:
        if label[1].casefold() in {"q", "question"}:
            return None
        text = text[label.end():]
    if _QUESTION_END.search(text) or not has_lexical_content(text):
        return None
    return text


def _blocks(text: str):
    """Treat blank lines and list items as boundaries, retaining interior wraps."""
    lines = []
    for line in text.splitlines(keepends=True):
        stripped = line.strip()
        bullet = _BULLET.match(stripped)
        if (bullet or not stripped or _FAQ_LABEL.match(stripped)) and lines:
            yield "".join(lines).strip()
            lines.clear()
        if not stripped:
            continue
        if bullet:
            if bullet.end() == len(stripped):
                yield stripped
                continue
            line = line.lstrip()[bullet.end():]
        lines.append(line)
    if lines:
        yield "".join(lines).strip()


def _sentences(text: str):
    for block in _blocks(text):
        start = 0
        for end in _END.finditer(block):
            fragment = block[start:end.end()].strip()
            if fragment.casefold().endswith(_ABBREVIATIONS):
                continue
            initialism = _DOTTED_INITIALISM.search(fragment)
            if initialism:
                next_char = block[end.end():].lstrip()[:1]
                # A leading locator such as "In the U.S." still needs a predicate,
                # even when a proper noun or number starts the continuation.
                if next_char.islower() or _LOCATION_LEAD.fullmatch(fragment[:initialism.start()]):
                    continue
            if fragment:
                yield fragment
            start = end.end()
        remainder = block[start:].strip()
        if remainder:
            yield remainder


def _extract(text: str, prefix: str) -> tuple[list[Passage], list[dict]]:
    passages = []
    skipped = []
    for fragment in _sentences(text):
        if not has_lexical_content(fragment):
            skipped.append({"text": fragment, "reason_code": "no_lexical_content"})
        else:
            passages.append(Passage(f"{prefix}{len(passages) + 1}", fragment))
    return passages, skipped


def split_evidence(reference: str) -> list[Passage]:
    passages, _ = _extract(reference, "E")
    return passages


def extract_claims(answer: str) -> tuple[list[Passage], list[dict]]:
    return _extract(answer, "C")

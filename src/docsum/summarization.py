"""Deterministic extractive summarization with no external model calls."""

import math
import re
from collections import Counter

_WORD_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9'-]*")
_SENTENCE_RE = re.compile(r"(?<=[.!?])\s+")

_STOP_WORDS = frozenset(
    """
    a an and are as at be been being but by for from had has have he her hers him
    his i if in into is it its me my of on or our ours she so than that the their
    theirs them then there these they this those to was we were what when where
    which who will with you your yours
    """.split()
)


def summarize_text(text: str, sentence_count: int = 5) -> str:
    """Return the highest-scoring original sentences in document order."""
    if sentence_count < 1:
        raise ValueError("sentence_count must be at least 1")

    sentences = [
        sentence.strip()
        for sentence in _SENTENCE_RE.split(text.strip())
        if sentence.strip()
    ]
    if len(sentences) <= sentence_count:
        return " ".join(sentences)

    tokenized = [
        [
            token.lower()
            for token in _WORD_RE.findall(sentence)
            if token.lower() not in _STOP_WORDS
        ]
        for sentence in sentences
    ]
    frequencies = Counter(token for tokens in tokenized for token in tokens)
    if not frequencies:
        return " ".join(sentences[:sentence_count])

    max_frequency = max(frequencies.values())
    normalized = {
        word: count / max_frequency for word, count in frequencies.items()
    }

    scores: list[float] = []
    for sentence, tokens in zip(sentences, tokenized, strict=True):
        if not tokens:
            scores.append(0.0)
            continue
        length_penalty = math.sqrt(len(tokens))
        score = sum(normalized[token] for token in tokens) / length_penalty
        scores.append(score)

    selected = sorted(
        sorted(range(len(sentences)), key=lambda index: scores[index], reverse=True)[
            :sentence_count
        ]
    )
    return " ".join(sentences[index] for index in selected)

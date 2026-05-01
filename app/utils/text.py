from __future__ import annotations

import re
from collections import Counter

WORD_RE = re.compile(r"[a-zA-Z0-9_\-\.]+")


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def tokenize(text: str) -> list[str]:
    return [token.lower() for token in WORD_RE.findall(text)]


def keyword_score(text: str, keywords: list[str]) -> float:
    if not text or not keywords:
        return 0.0
    text_tokens = set(tokenize(text))
    if not text_tokens:
        return 0.0
    matched = sum(1 for keyword in keywords if keyword.lower() in text_tokens or keyword.lower() in text.lower())
    return round(matched / max(len(keywords), 1), 4)


def jaccard_similarity(left: str, right: str) -> float:
    a = set(tokenize(left))
    b = set(tokenize(right))
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def top_tokens(text: str, limit: int = 5) -> list[str]:
    counts = Counter(tokenize(text))
    return [token for token, _ in counts.most_common(limit)]

"""Year-over-year similarity measures for text sections."""

import re
from collections import Counter

WORD = re.compile(r"[a-z]+")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+")


def word_counts(text):
    """Lowercased words, letters only (numbers change every year)."""
    return Counter(WORD.findall(text.lower()))


def jaccard(previous, current):
    """Overlap between the two vocabularies."""
    a, b = set(word_counts(previous)), set(word_counts(current))
    return len(a & b) / len(a | b)


def normalize(sentence):
    s = " ".join(sentence.split()).lower()   # also joins wrapped lines
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = re.sub(r"\d", "#", s)
    return s.rstrip(".!?:; ")


def sentence_set(text):
    return {normalize(s) for s in SENTENCE_END.split(text) if len(s.split()) >= 5}


def new_sentence_share(previous, current):
    """Share of this year's sentences that did not appear last year."""
    prev, curr = sentence_set(previous), sentence_set(current)
    return len(curr - prev) / len(curr)
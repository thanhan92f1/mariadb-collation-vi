"""Reference Vietnamese ordering.

Letters (29 + foreign f j w z in their Latin positions)::

    a ă â b c d đ e ê (f) g h i (j) k l m n o ô ơ p q r s t u ư v (w) x y (z)

Tones, as used by Vietnamese dictionaries::

    ngang < huyền (à) < hỏi (ả) < ngã (ã) < sắc (á) < nặng (ạ)

Comparison is multi-level, like the Unicode Collation Algorithm: first
letters only (primary), then tones position by position (secondary), then
case (tertiary). So ``ba < bà < bá < bác < bạc < bắc``.
"""

from __future__ import annotations

import unicodedata

_ALPHABET = "a ă â b c d đ e ê f g h i j k l m n o ô ơ p q r s t u ư v w x y z"
LETTERS: tuple[str, ...] = tuple(_ALPHABET.split())
_LETTER_RANK = {letter: i for i, letter in enumerate(LETTERS)}

TONES = ("", "\u0300", "\u0309", "\u0303", "\u0301", "\u0323")
TONE_NAMES = ("ngang", "huyền", "hỏi", "ngã", "sắc", "nặng")
_TONE_RANK = {mark: i for i, mark in enumerate(TONES)}

SortKey = tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]]


def split_tone(char: str) -> tuple[str, int]:
    """Split one character into (base letter incl. ă â ê ô ơ ư, tone rank)."""
    decomposed = unicodedata.normalize("NFD", char)
    tone = 0
    kept = []
    for ch in decomposed:
        if ch in _TONE_RANK:
            tone = _TONE_RANK[ch]
        else:
            kept.append(ch)
    return unicodedata.normalize("NFC", "".join(kept)), tone


def sort_key(word: str) -> SortKey:
    """Three-level key for ``word`` (letters outside the alphabet sort last)."""
    primary: list[int] = []
    secondary: list[int] = []
    tertiary: list[int] = []
    for char in unicodedata.normalize("NFC", word):
        base, tone = split_tone(char)
        lower = base.lower()
        primary.append(_LETTER_RANK.get(lower, len(LETTERS) + ord(lower)))
        secondary.append(tone)
        tertiary.append(0 if base == lower else 1)
    return tuple(primary), tuple(secondary), tuple(tertiary)


def compare_level(a: str, b: str) -> int:
    """0 if ``a`` and ``b`` differ already at primary level, 1 secondary, 2 tertiary, 3 equal."""
    ka, kb = sort_key(a), sort_key(b)
    for level in range(3):
        if ka[level] != kb[level]:
            return level
    return 3


def expected_order(words: list[str]) -> list[str]:
    return sorted(words, key=sort_key)

"""Probe a live server: list collations, measure ordering/equality/uniqueness."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from itertools import combinations
from typing import Any

from .alphabet import compare_level, expected_order
from .words import EQUALITY_PAIRS, ORDERING_WORDS, UNIQUE_CANDIDATES

BASELINE = (
    "utf8mb4_bin",
    "utf8mb4_general_ci",
    "utf8mb4_unicode_ci",
    "utf8mb4_unicode_520_ci",
    "utf8mb4_uca1400_ai_ci",
)
_NAME_RE = re.compile(r"^[a-z0-9_]{1,64}$")
_DUPLICATE_KEY = 1062


@dataclass
class CollationReport:
    name: str
    inversions: list[tuple[str, str]] = field(default_factory=list)
    """Pairs (x, y) with x < y expected but x sorted after y."""
    merged: list[tuple[str, str, int]] = field(default_factory=list)
    """Pairs expected distinct but equal; int = level where they differ (0/1/2)."""
    equality: dict[str, bool] = field(default_factory=dict)
    unique_rejected: list[str] = field(default_factory=list)


@dataclass
class ServerReport:
    version: str
    collations: list[CollationReport]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _check_name(name: str) -> str:
    if not _NAME_RE.match(name):
        raise ValueError(f"unexpected collation name {name!r}")
    return name


def _has_full_collation_name(cur: Any) -> bool:
    cur.execute(
        "SELECT COUNT(*) FROM information_schema.COLUMNS "
        "WHERE TABLE_SCHEMA = 'information_schema' "
        "AND TABLE_NAME = 'COLLATION_CHARACTER_SET_APPLICABILITY' "
        "AND COLUMN_NAME = 'FULL_COLLATION_NAME'"
    )
    return bool(cur.fetchone()[0])


def list_collations(cur: Any) -> list[str]:
    """Vietnamese collations of utf8mb4 plus a few baselines, as the server knows them.

    Since MariaDB 10.10 the UCA 14.0.0 collations are listed in
    ``information_schema.COLLATIONS`` without a character set
    (``uca1400_vietnamese_ai_ci``); their full per-charset names
    (``utf8mb4_uca1400_vietnamese_ai_ci``) are in
    ``COLLATION_CHARACTER_SET_APPLICABILITY.FULL_COLLATION_NAME``.
    """
    column = "FULL_COLLATION_NAME" if _has_full_collation_name(cur) else "COLLATION_NAME"
    cur.execute(
        f"SELECT DISTINCT {column} FROM information_schema.COLLATION_CHARACTER_SET_APPLICABILITY "
        "WHERE CHARACTER_SET_NAME = 'utf8mb4' "
        f"AND ({column} LIKE '%%vietnamese%%' OR {column} IN "
        f"({', '.join(['%s'] * len(BASELINE))})) ORDER BY {column}",
        BASELINE,
    )
    return [_check_name(str(row[0])) for row in cur.fetchall()]


def ranks_from_server(cur: Any, collation: str, words: tuple[str, ...]) -> dict[str, int]:
    """DENSE_RANK of every word when ordered by ``collation`` (equal -> same rank)."""
    cur.execute("DROP TEMPORARY TABLE IF EXISTS collvi_words")
    cur.execute(
        "CREATE TEMPORARY TABLE collvi_words (id INT PRIMARY KEY, "
        f"s VARCHAR(64) CHARACTER SET utf8mb4 COLLATE {_check_name(collation)} NOT NULL)"
    )
    cur.executemany("INSERT INTO collvi_words (id, s) VALUES (%s, %s)", list(enumerate(words)))
    cur.execute("SELECT id, DENSE_RANK() OVER (ORDER BY s) FROM collvi_words")
    return {words[int(i)]: int(rank) for i, rank in cur.fetchall()}


def compare_ranks(
    ranks: dict[str, int], words: tuple[str, ...]
) -> tuple[list[tuple[str, str]], list[tuple[str, str, int]]]:
    """Inversions and merges of ``ranks`` against the reference order."""
    ordered = expected_order(list(words))
    inversions: list[tuple[str, str]] = []
    merged: list[tuple[str, str, int]] = []
    for x, y in combinations(ordered, 2):
        if ranks[x] > ranks[y]:
            inversions.append((x, y))
        elif ranks[x] == ranks[y]:
            merged.append((x, y, compare_level(x, y)))
    return inversions, merged


def equality(cur: Any, collation: str) -> dict[str, bool]:
    result: dict[str, bool] = {}
    for label, left, right in EQUALITY_PAIRS:
        cur.execute(
            f"SELECT CONVERT(%s USING utf8mb4) COLLATE {_check_name(collation)} "
            "= CONVERT(%s USING utf8mb4)",
            (left, right),
        )
        result[label] = bool(cur.fetchone()[0])
    return result


def unique_rejected(cur: Any, collation: str) -> list[str]:
    """Insert candidates into a UNIQUE column; return those rejected as duplicates."""
    import pymysql

    cur.execute("DROP TEMPORARY TABLE IF EXISTS collvi_unique")
    cur.execute(
        "CREATE TEMPORARY TABLE collvi_unique ("
        f"s VARCHAR(64) CHARACTER SET utf8mb4 COLLATE {_check_name(collation)} NOT NULL, "
        "UNIQUE KEY (s))"
    )
    rejected: list[str] = []
    for value in UNIQUE_CANDIDATES:
        try:
            cur.execute("INSERT INTO collvi_unique (s) VALUES (%s)", (value,))
        except pymysql.err.IntegrityError as exc:
            if exc.args[0] != _DUPLICATE_KEY:
                raise
            rejected.append(value)
    return rejected


def probe(conn: Any) -> ServerReport:
    with conn.cursor() as cur:
        cur.execute("SELECT VERSION()")
        version = str(cur.fetchone()[0])
        reports = []
        for name in list_collations(cur):
            ranks = ranks_from_server(cur, name, ORDERING_WORDS)
            inversions, merged = compare_ranks(ranks, ORDERING_WORDS)
            reports.append(
                CollationReport(
                    name=name,
                    inversions=inversions,
                    merged=merged,
                    equality=equality(cur, name),
                    unique_rejected=unique_rejected(cur, name),
                )
            )
    return ServerReport(version=version, collations=reports)

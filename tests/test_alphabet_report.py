import json

import pytest

from collvi.alphabet import compare_level, expected_order, sort_key, split_tone
from collvi.cli import run
from collvi.probe import _check_name, compare_ranks
from collvi.report import matrix
from collvi.words import EQUALITY_PAIRS, ORDERING_WORDS


def test_split_tone() -> None:
    assert split_tone("ặ") == ("ă", 5)
    assert split_tone("ề") == ("ê", 1)
    assert split_tone("đ") == ("đ", 0)


def test_reference_order_examples() -> None:
    words = ["bắc", "bạc", "ba", "bác", "bà", "bấc", "bạ"]
    assert expected_order(words) == ["ba", "bà", "bạ", "bác", "bạc", "bắc", "bấc"]
    assert expected_order(["đa", "da", "e", "dà"]) == ["da", "dà", "đa", "e"]
    assert expected_order(["ư", "u", "v"]) == ["u", "ư", "v"]


def test_tone_order_is_dictionary_order() -> None:
    assert expected_order(["má", "mạ", "mã", "mà", "ma", "mả"]) == [
        "ma",
        "mà",
        "mả",
        "mã",
        "má",
        "mạ",
    ]


def test_compare_level() -> None:
    assert compare_level("a", "ă") == 0
    assert compare_level("a", "á") == 1
    assert compare_level("An", "an") == 2
    assert compare_level("an", "an") == 3


def test_ordering_words_are_unique_and_distinct() -> None:
    assert len(set(ORDERING_WORDS)) == len(ORDERING_WORDS)
    keys = {sort_key(w) for w in ORDERING_WORDS}
    assert len(keys) == len(ORDERING_WORDS)


def test_compare_ranks_detects_inversions_and_merges() -> None:
    words = ("a", "á", "ă", "b")
    perfect = {"a": 1, "á": 2, "ă": 3, "b": 4}
    assert compare_ranks(perfect, words) == ([], [])
    accent_insensitive = {"a": 1, "á": 1, "ă": 2, "b": 3}
    inv, merged = compare_ranks(accent_insensitive, words)
    assert inv == [] and merged == [("a", "á", 1)]
    wrong = {"a": 1, "á": 2, "ă": 4, "b": 3}
    inv, _ = compare_ranks(wrong, words)
    assert inv == [("ă", "b")]


def test_check_name() -> None:
    assert _check_name("utf8mb4_uca1400_vietnamese_ai_ci")
    with pytest.raises(ValueError):
        _check_name("x; DROP TABLE t")


def _server(version: str, name: str, merged: list[list[object]]) -> dict[str, object]:
    eq = {label: False for label, _, _ in EQUALITY_PAIRS}
    return {
        "version": version,
        "collations": [
            {
                "name": name,
                "inversions": [],
                "merged": merged,
                "equality": eq,
                "unique_rejected": ["Nguyen Van An"],
            },
        ],
    }


def test_matrix_markdown(tmp_path, capsys) -> None:  # type: ignore[no-untyped-def]
    a = _server("11.4.9-MariaDB", "c1", [])
    b = _server("10.11.15-MariaDB", "c2", [["a", "á", 1]])
    md = matrix([a, b])
    assert "| collation | 10.11 | 11.4 |" in md
    assert "| `c1` | — | exact |" in md
    assert "| `c2` | merges: 1 tone | — |" in md
    assert "`Nguyen Van An`" in md
    f1, f2 = tmp_path / "a.json", tmp_path / "b.json"
    f1.write_text(json.dumps(a))
    f2.write_text(json.dumps(b))
    run(["matrix", str(f1), str(f2)])
    assert capsys.readouterr().out == md


def test_expected_cli(capsys) -> None:  # type: ignore[no-untyped-def]
    run(["expected"])
    assert capsys.readouterr().out.startswith("a < à < ả < ã < á < ạ")

"""Run the probe against a live server (MARIADB_HOST) and check definitional facts."""

import os
from typing import Any

import pytest

from collvi.cli import _connect
from collvi.probe import probe

pytestmark = pytest.mark.integration


@pytest.fixture(scope="module")
def report() -> Any:
    if not os.environ.get("MARIADB_HOST"):
        pytest.skip("MARIADB_HOST not set")
    conn = _connect()
    try:
        return probe(conn)
    finally:
        conn.close()


def test_vietnamese_collations_exist(report: Any) -> None:
    names = {c.name for c in report.collations}
    assert any("vietnamese" in n for n in names)
    assert "utf8mb4_bin" in names


def test_binary_collation_distinguishes_everything(report: Any) -> None:
    binary = next(c for c in report.collations if c.name == "utf8mb4_bin")
    assert binary.merged == []
    assert binary.equality["a = á"] is False
    assert binary.equality["Đ = đ (case)"] is False
    # utf8mb4_bin is a PAD SPACE collation: trailing spaces are ignored.
    assert binary.equality["'a' = 'a ' (trailing space)"] is True
    assert binary.unique_rejected == ["Phạm Thu Hà "]


def test_accent_and_case_suffixes_mean_what_they_say(report: Any) -> None:
    for c in report.collations:
        if c.name.endswith("_ai_ci"):
            assert c.equality["a = á"], c.name
        if c.name.endswith("_as_ci"):
            assert not c.equality["a = á"], c.name
        if c.name.endswith("_ci"):
            assert c.equality["Đ = đ (case)"], c.name
        if c.name.endswith("_cs"):
            assert not c.equality["Đ = đ (case)"], c.name


def test_uca1400_vietnamese_listed_on_10_10_and_later(report: Any) -> None:
    major, minor = (int(x) for x in report.version.split(".")[:2])
    if (major, minor) < (10, 10):
        pytest.skip("UCA 14.0.0 collations were added in MariaDB 10.10")
    names = {c.name for c in report.collations}
    assert "utf8mb4_uca1400_vietnamese_ai_ci" in names
    assert "utf8mb4_uca1400_vietnamese_as_cs" in names


def test_vietnamese_ai_collations_ignore_only_tones(report: Any) -> None:
    by_name = {c.name: c for c in report.collations}
    for name, c in by_name.items():
        if "vietnamese" in name and "_ai_" in name:
            assert not c.equality["pho = phở"], name
            assert not c.equality["dao = Đào"], name
            assert not c.equality["a = ă"], name
    generic = by_name.get("utf8mb4_uca1400_ai_ci")
    if generic is not None:
        assert generic.equality["pho = phở"]
        assert generic.equality["dao = Đào"]

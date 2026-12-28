"""``collvi`` command line."""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from . import __version__
from .alphabet import expected_order
from .probe import probe
from .report import details, matrix
from .words import ORDERING_WORDS


def _connect() -> Any:
    import pymysql

    return pymysql.connect(
        host=os.environ.get("MARIADB_HOST", "127.0.0.1"),
        port=int(os.environ.get("MARIADB_PORT", "3306")),
        user=os.environ.get("MARIADB_USER", "root"),
        password=os.environ.get("MARIADB_PASSWORD", ""),
        database=os.environ.get("MARIADB_DATABASE", "test"),
        charset="utf8mb4",
        autocommit=True,
    )


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="collvi", description=__doc__)
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="command", required=True)
    pr = sub.add_parser("probe", help="probe the server in MARIADB_* env vars, write JSON")
    pr.add_argument("--out", type=Path, required=True)
    pr.add_argument("--details", type=Path, help="also write a Markdown details file")
    mx = sub.add_parser("matrix", help="build a Markdown matrix from probe JSON files")
    mx.add_argument("files", nargs="+", type=Path)
    sub.add_parser("expected", help="print the reference order of the test words")
    return p


def run(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if args.command == "probe":
        conn = _connect()
        try:
            report = probe(conn).to_dict()
        finally:
            conn.close()
        args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        if args.details:
            args.details.write_text(details(report), encoding="utf-8")
        sys.stdout.write(matrix([report]))
    elif args.command == "matrix":
        servers = [json.loads(f.read_text(encoding="utf-8")) for f in args.files]
        sys.stdout.write(matrix(servers))
    else:
        sys.stdout.write(" < ".join(expected_order(list(ORDERING_WORDS))) + "\n")
    return 0


def main() -> None:
    raise SystemExit(run())

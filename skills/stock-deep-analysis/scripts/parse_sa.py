#!/usr/bin/env python3
"""Parse stockanalysis.com HTML pages (page_*.html) into structured tables.

Usage:
    python3 parse_sa.py <dir-containing-page_*.html> [-o sa_tables.json]

Stdlib-only regex parser: extracts every <table> as {headers, rows}.
Output JSON: {"overview": [table,...], "statistics": [...], ...}
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

TABLE_RE = re.compile(r"<table[^>]*>(.*?)</table>", re.S | re.I)
ROW_RE = re.compile(r"<tr[^>]*>(.*?)</tr>", re.S | re.I)
CELL_RE = re.compile(r"<(th|td)[^>]*>(.*?)</\1>", re.S | re.I)
TAG_RE = re.compile(r"<[^>]+>")


def clean(cell_html: str) -> str:
    """Strip tags, decode entities, collapse whitespace of one table cell."""
    text = html.unescape(TAG_RE.sub(" ", cell_html))
    return re.sub(r"\s+", " ", text).strip()


def parse_tables(page_html: str) -> list[dict]:
    """Return list of {headers: [str], rows: [[str]]} for all tables on a page."""
    tables = []
    for body in TABLE_RE.findall(page_html):
        rows = []
        for row_html in ROW_RE.findall(body):
            cells = [clean(c) for _, c in CELL_RE.findall(row_html)]
            if any(cells):
                rows.append(cells)
        if len(rows) >= 2:
            tables.append({"headers": rows[0], "rows": rows[1:]})
    return tables


def main() -> int:
    """Parse every page_*.html in a directory into sa_tables.json."""
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("dir", help="directory containing page_*.html")
    ap.add_argument("-o", "--out", default=None, help="output JSON path")
    args = ap.parse_args()

    src = Path(args.dir).expanduser()
    result: dict[str, list] = {}
    for path in sorted(src.glob("page_*.html")):
        name = path.stem.replace("page_", "")
        try:
            tables = parse_tables(path.read_text(errors="ignore"))
        except OSError as err:
            print(f"ERR {name}: {err}", file=sys.stderr)
            continue
        result[name] = tables
        print(f"{name:12s} {len(tables)} tables")

    out = Path(args.out) if args.out else src / "sa_tables.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=1))
    print(f"-> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

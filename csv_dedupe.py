#!/usr/bin/env python3
"""Dedupe CSV by all columns or by --keys. Stdlib only."""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path


def main() -> int:
    p = argparse.ArgumentParser(description="Deduplicate CSV rows")
    p.add_argument("input", type=Path)
    p.add_argument("-o", "--output", type=Path, required=True)
    p.add_argument("--keys", help="Comma-separated column names to dedupe on")
    args = p.parse_args()

    with args.input.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            print("empty or missing header", file=sys.stderr)
            return 1
        keys = [k.strip() for k in args.keys.split(",")] if args.keys else list(reader.fieldnames)
        seen = set()
        rows = []
        for row in reader:
            sig = tuple(row.get(k, "") for k in keys)
            if sig in seen:
                continue
            seen.add(sig)
            rows.append(row)

    with args.output.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=reader.fieldnames)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} unique rows -> {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

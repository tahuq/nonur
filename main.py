#!/usr/bin/env python3
"""nonur: Checks every column whose header contains 'mail' for empty, malformed or repeated addresses.

Usage: python3 main.py [--json] [--quiet] [--max N] FILE [FILE ...]
Exit status: 0 nothing found, 1 findings, 2 a file could not be read.
MIT License. See LICENSE.
"""
import argparse
import json
import os
import sys

import csv
import io
import re

LABEL = r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
ADDR = re.compile(rf"^[A-Za-z0-9.!#$%&'*+/=?^_`{{|}}~-]+@{LABEL}(?:\.{LABEL})+$")


def check(text, base="."):
    """Return (line, message) for bad or repeated addresses in mail columns."""
    reader = csv.reader(io.StringIO(text, newline=""))
    header = next(reader, None)
    if not header:
        return [(1, "empty file")]
    cols = [i for i, h in enumerate(header) if "mail" in h.lower()]
    if not cols:
        return [(1, "no column with 'mail' in its name")]
    out, seen = [], {}
    for row in reader:
        n = reader.line_num
        for i in cols:
            v = row[i].strip() if i < len(row) else ""
            local = v.split("@")[0]
            if not v:
                out.append((n, f"empty {header[i]}"))
            elif not ADDR.match(v) or ".." in local or local.startswith(".") or local.endswith("."):
                out.append((n, f"malformed address {v!r}"))
            elif v.lower() in seen:
                out.append((n, f"{v} already on line {seen[v.lower()]}"))
            else:
                seen[v.lower()] = n
    return out



def main(argv=None):
    ap = argparse.ArgumentParser(prog="nonur", description="Checks every column whose header contains 'mail' for empty, malformed or repeated addresses.")
    ap.add_argument("files", nargs="+", help="files to check ('-' reads standard input)")
    ap.add_argument("--json", action="store_true", help="print one JSON object per finding")
    ap.add_argument("--quiet", action="store_true", help="print nothing; only set the exit status")
    ap.add_argument("--max", type=int, default=0, metavar="N", help="stop after N findings (0 = no limit)")
    args = ap.parse_args(argv)
    total = 0
    for path in args.files:
        try:
            text = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
        except (OSError, UnicodeDecodeError) as e:
            print(f"nonur: {path}: {e}", file=sys.stderr)
            return 2
        base = "." if path == "-" else os.path.dirname(path) or "."
        for line, message in sorted(check(text, base)):
            total += 1
            if not args.quiet:
                if args.json:
                    print(json.dumps({"file": path, "line": line, "message": message}))
                else:
                    print(f"{path}:{line}: {message}")
            if args.max and total >= args.max:
                return 1
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())

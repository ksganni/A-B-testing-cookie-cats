#!/usr/bin/env python3
"""Fetch a public Cookie Cats CSV mirror, or retain the existing local file on failure."""

from __future__ import annotations

import sys
from pathlib import Path
from urllib.request import urlretrieve

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw" / "cookie_cats.csv"

URL = (
    "https://raw.githubusercontent.com/ryanschaub/"
    "Mobile-Games-A-B-Testing-with-Cookie-Cats/master/cookie_cats.csv"
)


def main() -> int:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading Cookie Cats data to {OUT} ...")
    try:
        urlretrieve(URL, OUT)
        print("Download complete.")
        return 0
    except Exception as exc:  # noqa: BLE001
        if OUT.exists():
            print(f"Download failed ({exc}). Retaining existing file at {OUT}.")
            return 0
        print(f"Download failed and no local file exists: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

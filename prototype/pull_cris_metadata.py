#!/usr/bin/env python3
"""Pull TxDOT CRIS public metadata. No account, no query execution.

The CRIS Query Builder at cris.dot.state.tx.us/public/Query is an
Angular app whose background requests go to same-origin paths under
/public/Query/rest/. Read-only GETs work unauthenticated and return
field definitions, code tables, system messages, and published
queries. Query execution POSTs are gated by a browser fingerprint
and reCAPTCHA session. This script does not touch them and does not
bypass anything. Crash data itself comes from the Query Builder UI
in a real browser or from a registered public extract.

Checked Dec 20, 2026. Harris County is county 101 in the CNTY code
table, Houston is city 208, crash years run 2016 to 2026, and
results can be viewed for 1 to 75,000 matches.

Usage:
  python3 pull_cris_metadata.py [output-dir]
"""

import json
import sys
import time
from pathlib import Path

import requests

BASE = "https://cris.dot.state.tx.us/public/Query/rest/"
ENDPOINTS = [
    "authzcontext",
    "messages",
    "disclaimer",
    "querybuilderdata",
    "crisfieldsmetadata",
    "listtopqueries?queryCount=5",
]


def main(argv):
    out = Path(argv[1]) if len(argv) > 1 else Path(__file__).parent / "raw" / "cris"
    out.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    session.headers["User-Agent"] = (
        "OpenTow prototype research (local, polite, contact via opentow.io)"
    )
    for endpoint in ENDPOINTS:
        response = session.get(BASE + endpoint, timeout=60)
        response.raise_for_status()
        name = endpoint.split("?")[0] + ".json"
        (out / name).write_text(
            json.dumps(response.json(), indent=1), encoding="utf-8"
        )
        print(name, response.status_code, len(response.content), "bytes")
        time.sleep(1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

#!/usr/bin/env python3
"""Search Texas Comptroller entity data for GovTow company names.

Two free routes, checked Dec 20, 2026:

- Socrata Active Franchise Taxpayers, data.texas.gov/resource/9cir-efmm.json,
  no key for ordinary queries.
- Public-data API, api.comptroller.texas.gov/public-data/v1/public/,
  needs a free Tax Accounts API key in the COMPTROLLER_API_KEY
  environment variable, sent as the x-api-key header. Never commit
  the key.

Usage:
  COMPTROLLER_API_KEY=... python3 pull_comptroller.py "ACME TOWING"
  python3 pull_comptroller.py --socrata "ACME"

The API name search is strict phrase matching. Trailing INC and
spaced initials return nothing, so strip suffixes and punctuation
from the query. Entity status belongs in any match rule: an exact
name match often points at an ended or forfeited entity.
"""

import json
import os
import re
import sys
import time

import requests

API_BASE = "https://api.comptroller.texas.gov/public-data/v1/public"
SOCRATA = "https://data.texas.gov/resource/9cir-efmm.json"
SUFFIXES = {"LLC", "INC", "CORP", "CORPORATION", "CO", "COMPANY", "LTD", "LP", "LLP"}


def normalise(name):
    tokens = re.sub(r"[^A-Z0-9 ]", " ", name.upper()).split()
    return " ".join(t for t in tokens if t not in SUFFIXES)


def api_search(name, key):
    response = requests.get(
        API_BASE + "/franchise-tax-list",
        params={"name": normalise(name)},
        headers={"x-api-key": key, "Accept": "application/json"},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def api_details(taxpayer_id, key):
    response = requests.get(
        f"{API_BASE}/franchise-tax/{taxpayer_id}",
        headers={"x-api-key": key, "Accept": "application/json"},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def socrata_search(term):
    response = requests.get(
        SOCRATA,
        params={"$where": f"upper(taxpayer_name) like '%{term.upper()}%'", "$limit": 100},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    if argv[1] == "--socrata":
        print(json.dumps(socrata_search(argv[2]), indent=2))
        return 0
    key = os.environ.get("COMPTROLLER_API_KEY")
    if not key:
        print("Set COMPTROLLER_API_KEY, or use --socrata.", file=sys.stderr)
        return 2
    for name in argv[1:]:
        results = api_search(name, key)
        print(name, "->", json.dumps(results)[:500])
        time.sleep(1)  # about one request a second, as prototyped
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

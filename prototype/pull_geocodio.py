#!/usr/bin/env python3
"""Batch-geocode addresses with Geocodio, cache-first.

Needs a free Geocodio account. The key goes in the
GEOCODIO_API_KEY environment variable and is sent as the api_key
query parameter to api.geocod.io/v2.2. Never commit the key.

Free tier checked Dec 20, 2026: 2,500 lookups a day, no card,
results may be stored permanently. Every address counts as one
lookup, so dedupe before calling and keep the cache. Batches go in
chunks of 100. A 739-address batch timed out in the prototype
helper and may have spent lookups server-side.

Usage:
  GEOCODIO_API_KEY=... python3 pull_geocodio.py addresses.json

addresses.json is a JSON array of address strings. Results are
cached in raw/geocodio_cache.json and printed as JSON lines with
lat, lng, accuracy, and accuracy_type. Filter on accuracy and
state before any distance math. Typos and freeway descriptions in
source text produce place-level and out-of-state matches.
"""

import json
import os
import sys
from pathlib import Path

import requests

BASE = "https://api.geocod.io/v2.2"
ROOT = Path(__file__).parent
CACHE = ROOT / "raw" / "geocodio_cache.json"
CHUNK = 100


def load_cache():
    if CACHE.exists():
        return json.loads(CACHE.read_text(encoding="utf-8"))
    return {}


def save_cache(cache):
    CACHE.parent.mkdir(exist_ok=True)
    CACHE.write_text(json.dumps(cache), encoding="utf-8")


def geocode_batch(addresses, key):
    response = requests.post(
        BASE + "/geocode",
        params={"api_key": key},
        json=addresses,
        timeout=120,
    )
    response.raise_for_status()
    return response.json()


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    key = os.environ.get("GEOCODIO_API_KEY")
    if not key:
        print("Set GEOCODIO_API_KEY.", file=sys.stderr)
        return 2
    addresses = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    unique = sorted({a.strip().upper() for a in addresses if a.strip()})
    cache = load_cache()
    missing = [a for a in unique if a not in cache]
    print(f"{len(unique)} unique, {len(missing)} to geocode", file=sys.stderr)
    for start in range(0, len(missing), CHUNK):
        chunk = missing[start : start + CHUNK]
        payload = geocode_batch(chunk, key)
        for address, result in zip(chunk, payload.get("results", []), strict=False):
            cache[address] = result
        save_cache(cache)
    for address in unique:
        result = cache.get(address, {})
        best = (result.get("results") or [{}])[0]
        location = best.get("location") or {}
        print(
            json.dumps(
                {
                    "address": address,
                    "lat": location.get("lat"),
                    "lng": location.get("lng"),
                    "accuracy": best.get("accuracy"),
                    "accuracy_type": best.get("accuracy_type"),
                    "formatted_address": best.get("formatted_address"),
                }
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

#!/usr/bin/env python3
"""Pull Houston Active storage facilities and tow companies from TDLR.

The TDLR company inquiry at tdlr.texas.gov/tools_search is a legacy
server-rendered form with no JSON API. Search results paginate over
GET and detail pages are plain GETs, so a polite script can pull the
registry. Dec 20, 2026: 97 vehicle storage facilities and 408 tow
truck companies, Active, city Houston.

Outputs land in raw/ and csv/ and stay local. Detail pages carry
owner names and phone numbers. Never commit the outputs.

Polite by design: checks robots.txt first, waits over a second
between requests, stops on 403 or 429.
"""

import csv
import html
import re
import time
from pathlib import Path

import requests

ROOT = Path(__file__).parent
RAW = ROOT / "raw" / "tdlr"
CSV_DIR = ROOT / "csv"
BASE = "https://www.tdlr.texas.gov/tools_search/"
DELAY = 1.1
TOW_DETAIL_CAP = 300

session = requests.Session()
session.headers["User-Agent"] = (
    "OpenTow prototype research (local, polite, contact via opentow.io)"
)
_last = 0.0


def fetch(method, url, **kwargs):
    global _last
    wait = DELAY - (time.time() - _last)
    if wait > 0:
        time.sleep(wait)
    response = session.request(method, url, timeout=40, **kwargs)
    _last = time.time()
    if response.status_code in (403, 429):
        raise SystemExit(f"STOP: {response.status_code} from {url}, not evading")
    response.raise_for_status()
    return response


def check_robots():
    text = fetch("GET", "https://www.tdlr.texas.gov/robots.txt").text
    for line in text.splitlines():
        if line.strip().lower().startswith("disallow:"):
            path = line.split(":", 1)[1].strip()
            if path in ("/tools_search/", "/tools_search", "/"):
                raise SystemExit(f"STOP: robots.txt disallows {path}")


def clean(fragment):
    text = re.sub(r"<(script|style).*?</\1>", " ", fragment, flags=re.S | re.I)
    text = re.sub(r"<br\s*/?>", " | ", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", html.unescape(text)).strip(" |")


def pull_list(carrier_type):
    """POST the city search, then follow the all-on-one-page print link."""
    data = {
        "searchtype": "city",
        "namedata": "",
        "name_carrier_type": "COMPANY",
        "mcrdata": "",
        "citydata": "HOUSTON",
        "city_status": "A",
        "city_carrier_type": carrier_type,
        "zipcodedata": "",
        "zip_status": "A",
        "zip_carrier_type": "tow",
    }
    page = fetch("POST", BASE + "mccs_search_process.asp", data=data).text
    match = re.search(r'href="([^"]*pagenobreak=true[^"]*)"', page)
    if match:
        url = requests.compat.urljoin(BASE, html.unescape(match.group(1)))
        page = fetch("GET", url).text
    numbers = sorted(set(re.findall(r"mcrnumber=([0-9A-Z]+)", page)))
    return numbers


def pull_detail(number):
    page = fetch("GET", BASE + "mccs_display.asp", params={"mcrnumber": number}).text
    (RAW / f"{number}.html").write_text(page, encoding="utf-8")
    return {"mcrnumber": number, "text": clean(page)}


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    CSV_DIR.mkdir(exist_ok=True)
    check_robots()
    for carrier_type, name, cap in (
        ("vsf", "tdlr_vsf_houston", None),
        ("tow", "tdlr_towtruck_houston", TOW_DETAIL_CAP),
    ):
        numbers = pull_list(carrier_type)
        print(name, "listed", len(numbers))
        rows = [pull_detail(n) for n in numbers[:cap]]
        with open(CSV_DIR / f"{name}.csv", "w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=["mcrnumber", "text"])
            writer.writeheader()
            writer.writerows(rows)
        print(name, "details", len(rows))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Stopgap GovTow raw capture for OpenTow. One snapshot per run.

Pulls the GovTow advanced search (the public search behind
FindMyTowedCar.com) in repeat passes, because page ordering is
unstable between requests and one pass both duplicates and misses
tows. Every record received is stored, duplicates included, raw
fields untouched, wrapped with capture metadata. Deduplication
happens downstream in staging, on Towing_Id, not at capture:

    {"captured_at": "...", "pass": 1, "record": {...raw...}}

Every run takes its own snapshot of the source, holding the full
GovTow listing as captured in that run:

    <out-dir>/govtow-YYYY-MM-DDTHHMMSS.jsonl   (Houston time)
    <out-dir>/govtow-manifest.jsonl   (one line per run, no PII)

Snapshot files are immutable once written. A later run never
overwrites or appends to an earlier snapshot; it writes a new
timestamped file and a manifest entry referencing it. A daily
schedule therefore produces one snapshot per day, and manual
reruns produce additional snapshots.

Records contain license plates and VINs as published by GovTow.
Keep the output directory private and out of git.

This is a stopgap until the real pipeline exists. It will be
thrown away. Stdlib only.

Usage:
    python3 capture_govtow.py [--out-dir DIR] [--passes N]
                              [--min-completeness 0.95]

Exit code is non-zero when any data quality check fails. If SMTP
settings are present in the environment (OPENTOW_SMTP_HOST,
OPENTOW_SMTP_PORT, OPENTOW_SMTP_USERNAME, OPENTOW_SMTP_PASSWORD,
OPENTOW_ALERT_FROM, OPENTOW_ALERT_TO), a short plain-text failure
email is sent. Scheduling is wired separately, outside this
script.
"""

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import smtplib
import urllib.request
from datetime import date, datetime, timezone
from email.message import EmailMessage
from zoneinfo import ZoneInfo
from pathlib import Path

ENDPOINT = "https://api.govtow.com/HPDFMTC/Vehicle/GetVehicleSearch"
PAGE_SIZE = 20  # site default; larger pages overlap more
DELAY_SECONDS = 0.3
REQUIRED_FIELDS = ("Towing_Id", "TowedDate", "Storage_Location", "WreckerCompany")


def fetch_page(page_num, towed_to_date, retries=3):
    params = {
        "vehPlateNum": "",
        "vehVinNum": "",
        "stateId": "",
        "iP_Address": "",
        "towedFrom": "",
        "year": "",
        "makeId": "",
        "modelId": "",
        "towedFrmDate": "",
        "towedToDate": towed_to_date,
        "pageNum": page_num,
        "pageSize": PAGE_SIZE,
    }
    url = ENDPOINT + "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(
        url, headers={"User-Agent": "opentow-capture/0.1 (stopgap raw capture)"}
    )
    last_error = None
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as error:
            last_error = error
            if attempt < retries - 1:
                time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"page {page_num} failed after {retries} tries: {last_error}")


def run_pass(towed_to_date, stats):
    """One pass over all pages. Returns the records seen, in order."""
    rows = []
    page = 1
    while True:
        batch = fetch_page(page, towed_to_date)
        stats["pages_fetched"] += 1
        if not isinstance(batch, list):
            raise RuntimeError(f"page {page}: expected a list, got {type(batch)}")
        if not batch:
            if stats["recordcount"] and len(rows) < stats["recordcount"]:
                stats["empty_pages_mid_pagination"] += 1
            break
        rows.extend(batch)
        recordcount = batch[0].get("recordcount")
        if recordcount:
            stats["recordcount"] = int(recordcount)
        if stats["recordcount"] and len(rows) >= stats["recordcount"]:
            break
        page += 1
        time.sleep(DELAY_SECONDS)
    return rows


def parse_tow_date(record):
    for field in ("TowedDate", "towed"):
        value = record.get(field)
        if not value:
            continue
        for fmt in ("%m/%d/%Y %H:%M", "%m/%d/%Y"):
            try:
                return datetime.strptime(str(value).strip(), fmt).date()
            except ValueError:
                pass
    return None


def previous_recordcount(manifest_path):
    if not manifest_path.exists():
        return None
    last = None
    for line in manifest_path.read_text().splitlines():
        if line.strip():
            last = line
    if not last:
        return None
    try:
        return json.loads(last).get("recordcount")
    except json.JSONDecodeError:
        return None


def check(name, status, detail):
    return {"check": name, "status": status, "detail": detail}


def build_checks(stats, records, rows_received, lines_written,
                 prev_recordcount, min_completeness):
    checks = []
    recordcount = stats["recordcount"] or 0
    distinct = len(records)
    completeness = distinct / recordcount if recordcount else 0.0

    checks.append(check(
        "records_returned",
        "pass" if distinct else "fail",
        {"distinct_towing_ids": distinct, "recordcount": recordcount},
    ))
    checks.append(check(
        "completeness",
        "pass" if completeness >= min_completeness else "fail",
        {"ratio": round(completeness, 4), "threshold": min_completeness,
         "distinct_towing_ids": distinct, "recordcount": recordcount},
    ))
    checks.append(check(
        "lines_written",
        "pass" if lines_written == rows_received else "fail",
        {"lines_written": lines_written, "rows_received": rows_received},
    ))
    if prev_recordcount:
        drop = 1 - recordcount / prev_recordcount
        checks.append(check(
            "recordcount_vs_previous_run",
            "fail" if drop > 0.30 else "pass",
            {"recordcount": recordcount, "previous_recordcount": prev_recordcount,
             "drop_ratio": round(drop, 4)},
        ))
    else:
        checks.append(check(
            "recordcount_vs_previous_run", "warn",
            {"detail": "no previous manifest to compare against"},
        ))

    worst_dup_rate = max(stats["pass_duplicate_rates"] or [0.0])
    checks.append(check(
        "duplicate_rate_within_pass",
        "warn" if worst_dup_rate > 0.25 else "pass",
        {"worst_pass_duplicate_rate": round(worst_dup_rate, 4),
         "overall_duplicate_rate": round(
             1 - distinct / rows_received, 4) if rows_received else 0.0,
         "rows_received": rows_received,
         "distinct_towing_ids": distinct},
    ))

    missing = {}
    for field in REQUIRED_FIELDS:
        empty = sum(1 for r in records.values() if not str(r.get(field) or "").strip())
        missing[field] = round(empty / distinct, 4) if distinct else 1.0
    worst_missing = max(missing.values())
    checks.append(check(
        "required_fields_present",
        "fail" if worst_missing > 0.10 else "warn" if worst_missing > 0.01 else "pass",
        {"missing_rate_by_field": missing},
    ))

    tow_dates = [d for d in (parse_tow_date(r) for r in records.values()) if d]
    if tow_dates:
        oldest, newest = min(tow_dates), max(tow_dates)
        age_days = (date.today() - oldest).days
        checks.append(check(
            "tow_date_range",
            "warn" if age_days > 45 or newest > date.today() else "pass",
            {"oldest_tow_date": oldest.isoformat(),
             "newest_tow_date": newest.isoformat(),
             "unparseable": distinct - len(tow_dates)},
        ))
    else:
        checks.append(check("tow_date_range", "fail", {"detail": "no parseable tow dates"}))

    checks.append(check(
        "empty_pages_mid_pagination",
        "warn" if stats["empty_pages_mid_pagination"] else "pass",
        {"count": stats["empty_pages_mid_pagination"]},
    ))
    return checks, completeness


def format_alert_email(summary, manifest_path):
    """Build the failure email. Pure formatting, no sending."""
    lines = [
        "OpenTow GovTow capture failed its data quality checks.",
        "",
        f"Captured at: {summary['captured_at']}",
        f"Snapshot file: {summary['file']}",
        f"Manifest: {manifest_path}",
        f"API recordcount: {summary['recordcount']}",
        f"Rows received: {summary['rows_received']}",
        f"Distinct Towing_Ids captured: {summary['distinct_towing_ids']}",
        f"Completeness: {summary['completeness']:.1%}",
        f"Failed checks: {', '.join(summary['failed_checks'])}",
        "",
        "Check the manifest for per-check numbers before trusting",
        "today's snapshot. Listings live about 30 days, so a rerun",
        "tomorrow still recovers most of today.",
    ]
    message = EmailMessage()
    message["Subject"] = "OpenTow GovTow capture failed"
    message.set_content("\n".join(lines) + "\n")
    return message


def send_alert(summary, manifest_path):
    """Email the failure summary if SMTP env vars are set."""
    host = os.environ.get("OPENTOW_SMTP_HOST")
    sender = os.environ.get("OPENTOW_ALERT_FROM")
    recipient = os.environ.get("OPENTOW_ALERT_TO")
    if not (host and sender and recipient):
        print("email alert not configured "
              "(OPENTOW_SMTP_HOST / OPENTOW_ALERT_FROM / OPENTOW_ALERT_TO)",
              file=sys.stderr)
        return False
    message = format_alert_email(summary, manifest_path)
    message["From"] = sender
    message["To"] = recipient
    port = int(os.environ.get("OPENTOW_SMTP_PORT", "587"))
    username = os.environ.get("OPENTOW_SMTP_USERNAME")
    password = os.environ.get("OPENTOW_SMTP_PASSWORD")
    try:
        with smtplib.SMTP(host, port, timeout=30) as smtp:
            smtp.starttls()
            if username and password:
                smtp.login(username, password)
            smtp.send_message(message)
        return True
    except Exception as error:  # alerting must not mask the real failure
        print(f"alert email failed: {error}", file=sys.stderr)
        return False


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out-dir", default="capture",
                        help="directory for JSONL output and manifest (default: capture)")
    parser.add_argument("--passes", type=int, default=3,
                        help="max passes over the search (default: 3)")
    parser.add_argument("--min-completeness", type=float, default=0.95,
                        help="fail below this distinct/recordcount ratio (default: 0.95)")
    args = parser.parse_args(argv)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    now_houston = datetime.now(ZoneInfo("America/Chicago"))
    today = now_houston.date()
    stamp = now_houston.strftime("%Y-%m-%dT%H%M%S")
    data_path = out_dir / f"govtow-{stamp}.jsonl"
    suffix = 2
    while data_path.exists():  # same-second rerun: never overwrite
        data_path = out_dir / f"govtow-{stamp}-{suffix}.jsonl"
        suffix += 1
    manifest_path = out_dir / "govtow-manifest.jsonl"
    prev_recordcount = previous_recordcount(manifest_path)
    captured_at = datetime.now(timezone.utc).isoformat()

    stats = {"recordcount": 0, "pages_fetched": 0, "rows_seen": 0,
             "empty_pages_mid_pagination": 0, "pass_duplicate_rates": []}
    records = {}  # Towing_Id -> raw record, first seen, for checks only
    rows_all = []  # (pass, raw record) for every row received, dupes kept
    passes_run = 0
    error = None
    try:
        for pass_num in range(1, args.passes + 1):
            rows = run_pass(today.strftime("%m/%d/%Y"), stats)
            passes_run = pass_num
            stats["rows_seen"] += len(rows)
            ids_this_pass = [r.get("Towing_Id") for r in rows]
            if rows:
                stats["pass_duplicate_rates"].append(
                    1 - len(set(ids_this_pass)) / len(rows))
            before = len(records)
            for record in rows:
                rows_all.append((pass_num, record))
                towing_id = record.get("Towing_Id")
                if towing_id is not None and towing_id not in records:
                    records[towing_id] = record
            print(f"pass {pass_num}: {len(rows)} rows, "
                  f"{len(records)} distinct Towing_Ids so far")
            if pass_num > 1 and len(records) == before:
                break
            time.sleep(DELAY_SECONDS)
    except Exception as exc:  # write manifest and alert before exiting
        error = str(exc)

    # Write a new snapshot file. Existing snapshots are never edited.
    size_before = 0
    with data_path.open("x", encoding="utf-8") as handle:
        for pass_num, record in rows_all:
            line = {"captured_at": captured_at, "pass": pass_num, "record": record}
            handle.write(json.dumps(line, ensure_ascii=False) + "\n")

    # Re-read only the appended segment and count what landed.
    lines_written = 0
    with data_path.open("rb") as handle:
        handle.seek(size_before)
        for raw_line in handle:
            if raw_line.strip():
                json.loads(raw_line)
                lines_written += 1

    checks, completeness = build_checks(
        stats, records, len(rows_all),
        lines_written, prev_recordcount, args.min_completeness)
    if error:
        checks.append(check("fetch", "fail", {"error": error}))
    failed = [c for c in checks if c["status"] == "fail"]

    manifest = {
        "captured_at": captured_at,
        "file": data_path.name,
        "recordcount": stats["recordcount"],
        "previous_recordcount": prev_recordcount,
        "pages_fetched": stats["pages_fetched"],
        "passes_run": passes_run,
        "rows_received": len(rows_all),
        "distinct_towing_ids": len(records),
        "duplicate_rate": round(
            1 - len(records) / len(rows_all), 4) if rows_all else 0.0,
        "completeness": round(completeness, 4),
        "lines_written": lines_written,
        "checks": checks,
        "status": "fail" if failed else "pass",
    }
    with manifest_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(manifest) + "\n")

    print(f"recordcount {stats['recordcount']}, rows received {len(rows_all)}, "
          f"distinct {len(records)}, completeness {completeness:.1%}, "
          f"lines written {lines_written} to {data_path}")
    for c in checks:
        print(f"  {c['status']:4} {c['check']}: {c['detail']}")

    if failed:
        summary = {
            "source": "opentow-capture",
            "status": "fail",
            "captured_at": captured_at,
            "file": data_path.name,
            "recordcount": stats["recordcount"],
            "rows_received": len(rows_all),
            "distinct_towing_ids": len(records),
            "completeness": round(completeness, 4),
            "failed_checks": [c["check"] for c in failed],
        }
        print(f"CAPTURE FAILED: {json.dumps(summary)}", file=sys.stderr)
        send_alert(summary, manifest_path)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

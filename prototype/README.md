# Data-source prototype

A quick and dirty pull of the sources in
[`docs/data-sources.md`](../docs/data-sources.md) into a local
DuckDB, scoped to Houston and Harris County and capped at sample
sizes. It exists to look at the data and test how hard each source
is to pull. It is not the pipeline. The v1 short list and verified
endpoints are in [`docs/v1-sources.md`](../docs/v1-sources.md).

`pull.py` is the first pass: every free, no-key source, 13 pulled,
4 partial, 30 skipped. Later the same day, Dec 20, 2026, a second
pass prototyped the skipped sources that were free, and I created
two free accounts. The catalog ended at 21 pulled, 8
partial, 18 skipped. The second-pass pullers here are sanitised
versions that read keys from the environment:

- `pull_tdlr.py`: TDLR storage facility and tow company inquiry,
  plain GET pagination, no key.
- `pull_comptroller.py`: Texas Comptroller entity search. Socrata
  route needs no key. The API route reads `COMPTROLLER_API_KEY`.
- `pull_geocodio.py`: batch geocoding, cache-first, chunks of 100.
  Reads `GEOCODIO_API_KEY`. Free tier is 2,500 lookups a day, so
  dedupe addresses first.
- `pull_cris_metadata.py`: TxDOT CRIS public metadata GETs, no
  account. Query execution is fingerprint-gated and stays in a real
  browser or a registered extract.

```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
CENSUS_API_KEY=your-key .venv/bin/python pull.py
```

The Census key is optional; without it the direct ACS table is
skipped and Census Reporter covers population. Keys for the
second-pass pullers are read from the environment the same way and
are never committed. A run takes a few minutes, mostly GovTow paging and
Overpass, and rebuilds `opentow.duckdb`, `raw/*.json`, and
`csv/*.csv` from scratch. One source failing does not stop the rest;
the `catalog` table records all 47 sources from the doc with what
happened to each, and `_pull_log` records row counts per table.

Outputs contain real license plates and VINs as published by GovTow.
They stay local: `raw/`, `csv/`, and the DuckDB file are gitignored,
and none of it belongs in this repo.


## GovTow snapshot per run (stopgap)

`capture_govtow.py` is a stopgap raw capture script. It uses only the stdlib, and it will be thrown away when the real pipeline exists. Page ordering is unstable between requests, so it pulls the GovTow advanced search in repeat passes. Each run saves its own snapshot of the source, one file per run: `govtow-YYYY-MM-DDTHHMMSS.jsonl` (Houston time). The file holds the full listing as captured in that run. It stores every record it receives, duplicates included, with the raw fields untouched and capture metadata wrapped around them. Raw means raw: deduplication happens downstream in staging, on `Towing_Id`, where it is testable and reversible. At three passes, keeping the duplicates makes snapshot files roughly three times larger than a deduped listing. Each run also adds a manifest line to `govtow-manifest.jsonl`, with no plates or VINs in it.

Snapshot files are immutable once written. A later run never overwrites or appends to an earlier snapshot; it writes a new timestamped file, and its manifest entry references that file. A daily schedule therefore produces one snapshot per day, and manual reruns produce additional snapshots.

```
python3 capture_govtow.py --out-dir /path/to/private/capture
```

Each run checks itself: distinct tow IDs captured against the API's reported record count (it fails below 95% by default), lines written against rows received, record count against the previous run, duplicate rate, missing required fields, and tow date range. The manifest records rows received, distinct tow IDs, and the duplicate rate, so completeness stays measurable even though the snapshot keeps every row. Any failed check exits non-zero. If SMTP settings are in the environment, it also sends a short failure email. The variables are `OPENTOW_SMTP_HOST`, `OPENTOW_SMTP_PORT`, `OPENTOW_SMTP_USERNAME`, `OPENTOW_SMTP_PASSWORD`, `OPENTOW_ALERT_FROM`, and `OPENTOW_ALERT_TO`. Without them, the failure summary goes to stderr and the exit code still signals the failure. Scheduling is wired separately.

Snapshot outputs contain real license plates and VINs, so keep the output directory private. `prototype/capture/` is gitignored, and no snapshot file belongs in this repo.

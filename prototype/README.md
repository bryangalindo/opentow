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

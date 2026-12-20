# Data-source prototype

A quick and dirty pull of every free, no-key source in
[`docs/data-sources.md`](../docs/data-sources.md) into a local
DuckDB, scoped to Houston and Harris County and capped at sample
sizes. It exists to look at the data and test how hard each source
is to pull. It is not the pipeline.

```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
CENSUS_API_KEY=your-key .venv/bin/python pull.py
```

The Census key is optional; without it the direct ACS table is
skipped and Census Reporter covers population. Everything else needs
no key. A run takes a few minutes, mostly GovTow paging and
Overpass, and rebuilds `opentow.duckdb`, `raw/*.json`, and
`csv/*.csv` from scratch. One source failing does not stop the rest;
the `catalog` table records all 47 sources from the doc with what
happened to each, and `_pull_log` records row counts per table.

Outputs contain real license plates and VINs as published by GovTow.
They stay local: `raw/`, `csv/`, and the DuckDB file are gitignored,
and none of it belongs in this repo.

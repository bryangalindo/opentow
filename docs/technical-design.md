# Technical design

How OpenTow is built: capture and storage, then data and dbt, then the
site. Each section is written at the start of the phase that builds it
(see [roadmap.md](roadmap.md)), and the phase's gate needs it written
with its decisions logged in [decisions.md](decisions.md). The domain
language comes from [conceptual-model.md](conceptual-model.md).

## 1. Capture and storage

Not written yet. It gets written at the start of phase 1 and answers:

- Runner and schedule: what runs the daily capture, and when (open
  decision 3 in the roadmap).
- Raw archive: where captures live, who can read them, how long they are
  kept (open decision 2). Raw records hold VINs, plates, and owner
  fields, so they never enter this repo.
- Secrets: where credentials live and who can use them.
- Retries and reruns: what happens when a request fails, and when the
  same day is captured twice.
- Missed days: how a gap is found and recovered while the 30-day listing
  window still allows it.
- Manifest and alerts: records received against the source's record
  count, and an alert when a day is missed or incomplete.
- Tests: pytest, written first.

## 2. Data and dbt

Written at the start of phase 2, alongside `docs/logical-model.md`.
The draft below is the starting point.

dbt on DuckDB, with dbt's staging, intermediate, and marts layers. Raw
records stay in the private archive; only measure tables reach the site.

```mermaid
flowchart TD
    C["Capture · Python, daily<br/>all pages saved as received, plus a manifest"]
    R["Raw archive · private<br/>govtow/YYYY-MM-DD.jsonl, never edited"]
    S["Staging · views<br/>stg_govtow__snapshots"]
    I["Intermediate<br/>int_tow_snapshots (incremental), int_tows__double_reports_merged"]
    M["Marts · tables<br/>fct_tows, dimensions, measure tables"]
    W["Site · opentow.io<br/>JSON exports, aggregates only"]
    C --> R --> S --> I --> M --> W
```

Staging translates source fields into OpenTow's language at the boundary.
The Snapshot log is one incremental intermediate model. It is not built
with dbt's snapshot feature, which doesn't fit because GovTow has no
reliable updated-at timestamp and a Tow dropping off the list is itself
evidence.

Tests by layer: pytest and a missed-day alert for capture; source
freshness on the raw archive; `not_null` and `accepted_values` in
staging; unit tests for the Double Report and Settled rules; a unique Tow
key and Shares that add up to 100% in the marts.

Still to settle in this section:

- dbt project layout and model naming.
- Incremental strategy for the Snapshot log.
- Where dbt runs in CI, and how the DuckDB file moves between runs.
- The JSON export format the site reads.

## 3. Site

Not written yet. It gets written at the start of phase 3 and answers:

- How charts load the JSON exports, with no build step.
- How caveats and the Period and scope sit beside every number.
- The privacy check: no VIN, plate, or single home on any page.

# Roadmap

How OpenTow gets from a settled conceptual model to a public dashboard.
The language, measures, and source rules live in
[conceptual-model.md](conceptual-model.md), [metrics.md](metrics.md), and
[source.md](source.md); this file covers order, gates, and open decisions.
Written Dec 20, 2026.

## 1. Where OpenTow stands

Requirements and the conceptual model are done. There is no pipeline yet:
no daily capture, no logical model, no dbt project, no dashboard.

The critical path is the daily capture of GovTow. The source lists a tow
for about 30 days, so a day that goes uncaptured is lost for good. Seasons,
Spikes, and Time in storage all need history that nobody has collected yet.

The September 2025 samples came from an earlier private OpenTow pipeline.
If it still captures daily, OpenTow may already hold more than a year of
history, and the timeline in section 4 moves up by that much (open
decision 1).

## 2. Phases

Five phases, with a gate between each. Phase 0 is done, and everything
after the headline dashboard is a backlog taken one item at a time.

```mermaid
flowchart TD
    P0["0 · Questions and conceptual model<br/>done Dec 20, 2026"]
    P1["1 · Start daily capture<br/>now"]
    P2["2 · Thin slice"]
    P3["3 · Headline dashboard"]
    P4["4 · Grow"]
    P0 -->|conceptual model settled| P1
    P1 -->|7 days captured, manifests complete| P2
    P2 -->|dbt build green, samples give 345 Tows| P3
    P3 -->|Period and scope on every number, privacy check| P4
```

| Phase | Status | Deliverables | Exit criteria |
|---|---|---|---|
| 0 · Questions and conceptual model | Done | conceptual-model.md, metrics.md, source.md, decisions.md | Conceptual model settled |
| 1 · Start daily capture | Not started | Capture script with pytest, private raw archive, daily schedule, manifest, missed-day alert | 7 straight days captured with complete manifests |
| 2 · Thin slice | Not started | logical-model.md, dbt project, staging, intermediate, `fct_tows` and its dimensions, JSON export, first chart | `dbt build` green; the samples give 348 source identifiers and 345 Tows |
| 3 · Headline dashboard | Not started | Wrecker name matching seed, Tow count by company and lot, Lot Concentration | Every number states its Period and scope; privacy check passed |
| 4 · Grow | Not started | Outside sources one at a time; Time in storage, fees, Spikes, and seasons as history allows | Each outside source checked for coverage, cost, licence, and stable definitions |

The thin slice starts with the logical model, written up as
`docs/logical-model.md` from the draft in section 3. Capture needs no
logical model, because it keeps raw records as received.

## 3. Draft models

### Logical

The first business process is the Tow, at one row per Tow after Double
Reports merge. A daily Observation log sits underneath it for provenance
and is never published. Storage Stays wait until a release lifecycle is
observed (decision 5).

| Fact table | Type | Grain | Date | Wrecker Company | Storage Lot | Towed-From Location | Area | Vehicle | Tow Type |
|---|---|---|---|---|---|---|---|---|---|
| Tow | Transaction | One row per Tow | Tow Date | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Observation | Periodic snapshot | One row per Tow per daily capture | Observation date | | | | | | |

A Tow is one event, so it is a transaction fact. The Observation log
drives First Seen, Last Seen, Aged Out, and Settled. Storage Stays, when
they come, become an accumulating snapshot built from that log: one row
per stay, updated as each milestone arrives.

Measures from the Tow fact:

- Tow count: distinct tow keys, split by any dimension.
- Lot Concentration: Tows grouped by Wrecker Company and Storage Lot.
- Extra Haul: a column on the Tow fact, added in phase 4.
- Time in storage and Maximum storage fees: later, from Storage Stays.

Keys and dimensions:

- Tow key: OpenTow's own surrogate, from the Vehicle stand-in, Storage
  Lot, and Tow Date (decision 10). A Tow with no Vehicle identifier keeps
  its source identifier, so nothing merges by guesswork. Source
  identifiers stay on the fact as a degenerate dimension.
- Every dimension has an Unknown member, so unknown values form their own
  group and stay in Share denominators (decision 13).
- Wrecker Company: raw names map to one company through a reviewed seed
  of name variants. The samples hold 125 raw names.
- Vehicle: a stable stand-in key (a salted hash of the VIN, else plate and
  state), make, model year, and later the decoded model. No real VIN
  reaches a published table.
- Towed-From Location: normalised address, geocode, Super Neighborhood.
  Published only as places with many Tows of different Vehicles, never a
  single home.
- Date: weekday, month, season, US federal holiday, Settled flag.
- Tow Type: Incident Management, Private Property, or Unknown. Every Tow
  is Unknown until the source shows the type.
- History: every dimension overwrites (type 1) to start. The Observation
  log already keeps every value the source reported.

### Physical

The physical model is dbt on DuckDB, with dbt's staging, intermediate,
and marts layers. Raw records stay in a private archive; only measure
tables reach the site.

```mermaid
flowchart TD
    C["Capture · Python, daily<br/>all pages saved as received, plus a manifest"]
    R["Raw archive · private<br/>govtow/YYYY-MM-DD.jsonl, never edited"]
    S["Staging · views<br/>stg_govtow__observations"]
    I["Intermediate<br/>int_tow_observations (incremental), int_tows__double_reports_merged"]
    M["Marts · tables<br/>fct_tows, dimensions, measure tables"]
    W["Site · opentow.io<br/>JSON exports, aggregates only"]
    C --> R --> S --> I --> M --> W
```

Staging translates source fields into OpenTow's language at the boundary.
The Observation log is one incremental intermediate model. dbt snapshots
don't fit, because GovTow has no reliable updated-at timestamp and a Tow
dropping off the list is itself evidence.

Tests by layer: pytest and a missed-day alert for capture; source
freshness on the raw archive; `not_null` and `accepted_values` in
staging; unit tests for the Double Report and Settled rules; a unique Tow
key and Shares that add up to 100% in the marts.

## 4. What unlocks as history grows

Spikes, seasons, holidays, and Time in storage wait on observed history,
so the capture start date sets their schedule. The first capture should bring in about 30 past Tow
Dates, and each later day settles the Tow Date about 30 days back. The
30-day boundary is the source's stated rule; the first weeks of capture
should confirm it.

Example dates assume capture starts Monday, Jan 4, 2027.

| Capture day | Example date | What unlocks | Why it waits |
|---|---|---|---|
| 1 | Jan 4, 2027 | Tow count by day, company, and lot for about 30 past Tow Dates; the oldest are Settled | One capture sees everything still listed |
| 7 | Jan 10, 2027 | Capture proven stable; first evidence on whether Status changes over a Tow's life | Needs repeated sightings of the same Tows |
| ~31 | Feb 3, 2027 | First 30-day cohort for Time in storage; Aged Out and Presumed Released seen; Received and Releases unknowns testable | A stay must be watched from Received to day 30 |
| ~57 | Mar 1, 2027 | Spike flags on the day breakdown | Each day needs 8 Settled weeks of the same weekday before it |
| ~335 | Dec 4, 2027 | Seasons in the calendar breakdown | Needs a full year of Settled Tow Dates |
| Ongoing | Each holiday | Holiday comparisons, one federal holiday at a time | Each holiday must pass once |

## 5. Open decisions

The first three block capture. Leanings are proposals; each settled one
goes into [decisions.md](decisions.md) as decision 20 onward.

| # | Decision | Options | Leaning | Blocks |
|---|---|---|---|---|
| 1 | Is the original private pipeline still capturing? | Yes, with an archive since Sept 2025; no | Find out first | The section 4 timeline |
| 2 | Where the raw archive lives | Private Cloudflare R2 bucket; private GitHub repo; local disk with backup | R2: the site already runs on Cloudflare, and raw records hold VINs, plates, and owner fields that never touch this repo | Capture |
| 3 | What runs the daily capture | GitHub Actions schedule; Cloudflare Worker cron; Airflow | The simplest runner that works unattended; first test whether GovTow blocks cloud IP addresses | Capture |
| 4 | How Vehicle identifiers are kept (deferred) | Real VIN kept; salted hash stand-in; stand-in plus one-time VIN decode | Stand-in plus one-time decode | Thin slice |

Defaults that need no decision: dbt builds in CI after each capture, and
measures are plain mart tables with no semantic layer.

## 6. Next steps

- [ ] Find out whether the original private pipeline still captures, and
  where its archive is (decision 1).
- [ ] Settle the raw archive location and the capture runner (decisions
  2 and 3).
- [ ] Probe the GovTow search API from the chosen runner: IP blocks, rate
  limits, page size, and the `recordcount` field.
- [ ] Write the capture script test-first with pytest. It saves each
  day's response as received, plus a manifest comparing records received
  with the source's record count.
- [ ] Schedule it daily, with an alert when a day is missed or incomplete.
- [ ] Write `docs/logical-model.md` from section 3 and log its decisions.
- [ ] Scaffold dbt with DuckDB over `data/samples`. First failing tests:
  348 distinct source identifiers become 345 Tows once the three sample
  Double Reports merge, and no Tow Time is 00:00.

## Sources

Method checked Dec 20, 2026.

- Kimball Group, [four-step dimensional design process](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/four-4-step-design-process/),
  [the Kimball lifecycle](https://www.kimballgroup.com/?p=16145), and
  [accumulating snapshot fact tables](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/accumulating-snapshot-fact-table/).
- Reis and Housley, [the data engineering lifecycle](https://www.oreilly.com/library/view/fundamentals-of-data/9781098108298/ch02.html).
- dbt, [how we structure our dbt projects](https://docs.getdbt.com/best-practices/how-we-structure/1-guide-overview)
  and [snapshots](https://docs.getdbt.com/docs/build/snapshots).

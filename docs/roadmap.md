# Roadmap

How OpenTow gets from a settled conceptual model to a public dashboard.
The language, measures, and source rules live in
[conceptual-model.md](conceptual-model.md), [metrics.md](metrics.md), and
[govtow.md](govtow.md); this file covers order, gates, and open decisions.
Written Dec 20, 2026.

## 1. Where OpenTow stands

Requirements and the conceptual model are done. There is no pipeline yet:
no daily capture, no logical model, no dbt project, no dashboard.

Checkpoint, Dec 20, 2026: a throwaway prototype pulled every free
source in [data-sources.md](data-sources.md) into a local DuckDB, 13
pulled, 4 partial, 30 skipped for contract, records-request, paid, or
restricted reasons. The puller is in `prototype/` and the doc records
how each source was pulled. It is not the pipeline and its outputs
stay local, because they contain real plates and VINs. GovTow's
search ordering shifts between requests, so capture needs repeat
passes unioned on distinct Towing_Ids. The TDLR registry has no
storage facilities and almost no addresses, and Harris County's
lookup sits behind a captcha. Pick up at section 6.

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
    P1 -->|capture design written, 7 days captured| P2
    P2 -->|data design written, dbt build green, 345 Tows| P3
    P3 -->|site design written, Period and scope shown, privacy check| P4
```

| Phase | Status | Deliverables | Exit criteria |
|---|---|---|---|
| 0 · Questions and conceptual model | Done | conceptual-model.md, metrics.md, govtow.md, decisions.md | Conceptual model settled |
| 1 · Start daily capture | Not started | Capture design (technical-design.md §1), then the capture script with pytest, private raw archive, daily schedule, manifest, missed-day alert | Design written, decisions 2 and 3 logged; 7 straight days captured with complete manifests |
| 2 · Thin slice | Not started | Logical model and data design (logical-model.md, technical-design.md §2), then the dbt project, staging, intermediate, `fct_tows` and its dimensions, JSON export, first chart | Design written; `dbt build` green; the samples give 348 source identifiers and 345 Tows |
| 3 · Headline dashboard | Not started | Site design (technical-design.md §3), then the wrecker name matching seed, Tow count by company and lot, Lot Concentration | Design written; every number states its Period and scope; privacy check passed |
| 4 · Grow | Not started | Outside sources one at a time, each with a short design note first; Time in storage, fees, Spikes, and seasons as history allows | Each outside source checked for coverage, cost, licence, and stable definitions |

Each build phase opens with a short design for what it builds, before
any code. Capture needs no logical model, because it keeps raw records as
received.

## 3. Design

### Logical model (draft)

The model is named in domain terms only
([conceptual-model.md](conceptual-model.md)). Source record terms
([govtow.md](govtow.md)) appear only in the provenance section below and
in the rules that build a Tow from source records. Metric terms
([metrics.md](metrics.md)) are calculated from the model in measure
tables and never stored on a fact.

The first business process is the Tow, at one row per Tow. Storage Stays
wait until a release lifecycle is observed (decision 5).

| Fact table | Type | Grain | Date | Wrecker Company | Storage Lot | Towed-From Location | Area | Vehicle | Tow Type |
|---|---|---|---|---|---|---|---|---|---|
| Tow | Transaction | One row per Tow | Tow Date | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

A Tow is one event, so it is a transaction fact. Storage Stays, when
they come, become an accumulating snapshot (Kimball's term): one row per
stay, with Received and Released filled in as each happens.

Measures from the Tow fact, each calculated in a measure table:

- Tow count: distinct tow keys, split by any dimension.
- Lot Concentration: Tows grouped by Wrecker Company and Storage Lot.
- Extra Haul: from a haul distance on the Tow fact (Towed From to
  Storage Lot), compared with the distance to the nearest Storage Lot
  that could have taken the Vehicle. Added in phase 4.
- Time in storage and Maximum storage fees: later, from Storage Stays.

Keys and dimensions:

- Tow key: OpenTow's own surrogate, from the Vehicle stand-in, Storage
  Lot, and Tow Date (decision 10). A Tow with no Vehicle identifier is
  keyed from its source identifier, so nothing merges by guesswork. Source
  identifiers are not on the Tow fact; see Provenance.
- Every dimension has an Unknown member, so unknown values form their own
  group and stay in Share denominators (decision 13). Group labels shown
  on the site are domain words, not source record terms.
- Wrecker Company: raw names map to one company through a reviewed seed
  of name variants. The samples hold 125 raw names.
- Vehicle: a stable stand-in key (a salted hash of the VIN, else plate and
  state), make, model year, and later the decoded model. No real VIN
  reaches a published table.
- Towed-From Location: normalised address, geocode, Super Neighborhood.
  Published only as places with many Tows of different Vehicles, never a
  single home.
- Area: Houston Super Neighborhoods (decision 15). Area is not yet in
  any term table.
- Date: weekday, month, season, US federal holiday. Calendar attributes
  only, because outside sources such as weather share it.
- Tow Type: Incident Management, Private Property, or Unknown. Every Tow
  is Unknown until the source shows the type.
- History: every dimension overwrites (type 1) to start. The Snapshot
  log already keeps every value the source reported.

Provenance, never published and not a business process:

- Snapshot log: one row per Tow per daily Snapshot (a periodic snapshot,
  in Kimball's term). It drives First Seen, Last Seen, Aged Out, and
  Settled. Settled belongs to a Tow Date, so it lives here, not on the
  Date dimension.
- Source identifiers: which source identifiers make up each Tow. A
  Double Report gives one Tow more than one.
- When Storage Stays come, this section gives evidence for Received and
  Released.

### Technical design

[technical-design.md](technical-design.md) is one doc that grows a
section per phase: capture and storage (phase 1), data and dbt (phase 2),
and the site (phase 3). It holds the draft physical model, dbt on DuckDB
with staging, intermediate, and marts layers.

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
goes into [decisions.md](decisions.md) as decision 22 onward.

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
- [ ] Write the capture design (technical-design.md §1) and settle the
  raw archive location and the capture runner (decisions 2 and 3).
- [ ] Probe the GovTow search API from the chosen runner for IP blocks
  and rate limits. Page size and `recordcount` are answered. Use
  pageSize 20, the site default. Ordering is unstable between
  requests, so one pass over the pages missed about a fifth of the
  tows on Dec 20, 2026 (607 distinct of 769), and three passes
  unioned to 758.
- [ ] Write the capture script test-first with pytest. It saves each
  day's response as received, repeats passes until the distinct
  Towing_Id count stops growing, and writes a manifest comparing
  distinct Towing_Ids captured with the source's record count. Rows
  received is not a completeness measure.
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

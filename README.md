# OpenTow

Open data on police-reported tows in Houston.

OpenTow is built on data from Find My Towed Car, powered by GovTow, a
service of the Houston Police Department's Auto Dealers Detail. That
source covers HPD-reported tows only, searchable within 30 days of tow
and 30 days after release, so every number here means HPD-reported tows
recorded in GovTow, never all tows in Houston.

## Status

Conceptual model settled, December 2026. No dashboard yet. The model
defines what exists in Houston towing, what the words mean, and what
questions the data should answer, before any technical design.

## Docs

- [Conceptual data model](docs/conceptual-model.md): ubiquitous
  language, entities and relationships, and attributes.
- [Metrics](docs/metrics.md): questions, measures, and breakdowns.
- [Data sources](docs/data-sources.md): every candidate source, what it
  costs, how hard it is to pull on a schedule, and which metrics it feeds.
- [Source](docs/source.md): GovTow scope rules, counting rules, unknowns,
  and evidence from the samples.
- [Decisions](docs/decisions.md): every settled decision, and what is
  deferred.
- [Roadmap](docs/roadmap.md): phases, gates, draft logical and physical
  models, and open decisions.
- [Technical design](docs/technical-design.md): capture and storage, data
  and dbt, and the site, one section per phase.

# OpenTow

Open data on police-reported tows in Houston. Live at
[opentow.io](https://opentow.io), with a
[build log](https://opentow.io/logs/).

Who tows vehicles in Houston, from where, to which storage lots, and
how concentrated is it? OpenTow describes towing. It does not judge
any company, lot, or property.

OpenTow is built on data from Find My Towed Car, powered by GovTow, a
service of the Houston Police Department's Auto Dealers Detail. That
source covers HPD-reported tows only, searchable within 30 days of tow
and 30 days after release, so every number here means HPD-reported tows
recorded in GovTow, never all tows in Houston.

## Status

Conceptual model, metrics, and roadmap settled, December 2026. No
dashboard or pipeline yet. Daily capture comes first, because the
source only lists a tow for about 30 days.

## Docs

- [Conceptual data model](docs/conceptual-model.md): ubiquitous
  language, entities and relationships, and attributes.
- [Metrics](docs/metrics.md): questions, measures, breakdowns, and
  metric terms.
- [Data sources](docs/data-sources.md): every candidate source, what it
  costs, how hard it is to pull on a schedule, and which metrics it feeds.
- [GovTow](docs/govtow.md): scope rules, counting rules, source
  record terms, unknowns, and evidence from the samples.
- [Decisions](docs/decisions.md): every settled decision, and what is
  deferred.
- [Roadmap](docs/roadmap.md): phases, gates, draft logical and physical
  models, and open decisions.
- [Technical design](docs/technical-design.md): capture and storage, data
  and dbt, and the site, one section per phase.

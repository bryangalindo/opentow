# Conceptual data model

Conceptual model only: what exists in Houston towing, what the words mean,
and what questions the data should answer. No tables, columns, or pipeline
design. Settled with Bryan Dec 17-20, 2026, one decision at a time.

## 1. Purpose and scope

OpenTow is an analytical view of towing data for Houston, sourced from
Find My Towed Car, powered by GovTow, a service of the Houston Police
Department's Auto Dealers Detail, which regulates storage lots and wreckers.

Scope rules stated by the source, which bound every metric:

- HPD-reported tows only. Not included: stolen vehicles; tows by City of
  Houston Municipal Courts, Houston Airport System, METRO, Houston
  Independent School District Police, or Harris County Sheriff's Office.
- Vehicles are searchable only within 30 days of tow, and 30 days after
  release.
- Therefore "number of towings" in OpenTow always means: number of
  HPD-reported tows recorded in GovTow. Never all tows in Houston.

Out of scope: vehicle owner and lien holder. They exist in the wider
towing domain (notification, release, auction) but are outside OpenTow's
context. No owner-shaped concept enters the model or metrics. Revisit only
if source fields populate, a metric needs them, and a privacy review
happens first.

## 2. Ubiquitous language

One term per concept, one concept per term. The same words are used in
conversation, documents, metrics, and eventually code.

| Term | Means | Does not mean |
|---|---|---|
| Tow | One vehicle being towed once, from a place, by a wrecker company, to a storage lot | One record in a daily query result |
| Tow Date | The calendar date the tow happened. Always known | Query date; received date; record creation date |
| Tow Time | The time of day the tow happened, when actually reported. Otherwise explicitly unknown | Midnight. A reported 00:00 means time unknown |
| Towed From | The place the vehicle was picked up | The storage lot's address |
| Vehicle | The vehicle that was towed, identified primarily by VIN, with license plate and state as fallback evidence | A license plate alone; plates change and are reissued |
| Vehicle Unidentified | A tow whose vehicle has neither VIN nor plate. Counted in tow totals, excluded visibly from repeat-vehicle metrics | A tow that did not happen |
| Wrecker Company | The company that performed the tow | The storage lot, even when names overlap |
| Storage Lot | The licensed place where a towed vehicle is held. Glossary alias: vehicle storage facility | Wrecker company; a generic location |
| Lot Contact | The storage lot's phone number | The wrecker company's phone |
| Storage Stay | The period a vehicle is held at a storage lot, from received to released | The tow itself; a stay begins after the tow ends |
| Received | The vehicle arrived at the storage lot | The tow happened |
| Released | The vehicle left the storage lot | Searchable forever; the source drops it after 30 days |
| Status | Where a vehicle is in the stay lifecycle, as reported by the source: Towed, Received observed | A proven lifecycle progression. See Unknowns |
| Disposition | How the tow was dispositioned, as reported by the source | Status. Meaning not yet defined. See Unknowns |
| Make | The vehicle's manufacturer, by name | Model. The source API carries a make code and no model |
| VIN | Vehicle Identification Number, the vehicle's primary identifier | License plate |

Words that are not OpenTow terms: storage facility as a synonym (alias
only), impound lot, storage location, towing as a countable noun,
snapshot as a domain entity.

## 3. Entities and relationships

```mermaid
erDiagram
    WRECKER_COMPANY ||--o{ TOW : performs
    VEHICLE ||--o{ TOW : "is towed in"
    TOW ||--|| STORAGE_STAY : creates
    STORAGE_LOT ||--o{ STORAGE_STAY : holds
    TOW }o--|| TOWED_FROM_LOCATION : "begins at"
```


- **Tow** — the central event. A tow has its own identity in OpenTow.
  The source system's towing identifier is a reference to the tow, assumed
  one-to-one and monitored. A tow is not a query result row.
- **Vehicle** — its own entity, identified as defined above.
- **Wrecker Company** — performs tows.
- **Storage Lot** — holds vehicles after tows.
- **Storage Stay** — a defined concept in the language. A tow creates a
  storage stay at a storage lot. Whether a stay is modelled separately
  from the tow is an implementation decision, deferred until a lot
  transfer, second stay, or release lifecycle is actually observed.
- **Towed-From Location** — where the tow began. A place described by
  address, not yet a place entity with its own identity.

Relationships, in plain verbs:

- A Wrecker Company performs many Tows.
- A Tow moves one Vehicle from one Towed-From Location to one Storage Lot.
- A Vehicle can be towed many times. Repeat tows are a metric, so vehicle
  identity matters.
- A Tow creates one Storage Stay at one Storage Lot.
- A Storage Lot holds many Vehicles over time, each through a Storage Stay.

Lifecycle, as far as observed: a vehicle is towed, received at a storage
lot, and eventually released. Auction and disposal of abandoned vehicles
exist in the wider GovTow domain but have not been observed in this data,
and may simply age out of the 30-day window.

## 4. Attributes by concept

Conceptual placement only. Which fields exist in the source, and how they
are stored, is a later technical question.

- **Vehicle**: VIN, license plate and state, make, year, body colour.
- **Tow**: Tow Date, Tow Time when known, Towed From, disposition,
  stolen / blocked / paid flags (meanings unknown, see section 7).
- **Wrecker Company**: name, tow truck license.
- **Storage Lot**: name, address, phone (Lot Contact).
- **Storage Stay**: status, received date and time, released date and time.

Not attributes of any concept: query-window dates, masked VIN, duplicate
status field, undefined source flags, audit actor identifiers, owner
fields. They exist in the source; they do not enter OpenTow's language.

## 5. Metrics catalog

### Core metrics, frozen

1. **Tows per day** — distinct Tows by Tow Date.
2. **Tows by wrecker company** and **tows by storage lot** — share of
   HPD-reported tows. Wrecker names need normalisation; lots are
   identifiable.
3. **Repeat-tow vehicles** — vehicles towed more than once in a period,
   under the Vehicle identity rule. Unidentified vehicles are excluded
   visibly, with the count reported.
4. **Data completeness** — records fetched versus the source's own record
   count per query. An internal trust metric, not a public one.
5. **Tows by calendar** — day of week, holiday, month. A generated date
   dimension; no external source needed.

### Proposed metrics, gated on source checks

Each enrichment is a separate context OpenTow conforms to, evaluated one
at a time for coverage, cost, licence, and definition stability before
any metric depending on it is published.

- **Geography**: tows by ZIP code, neighbourhood, or district, from
  Towed-From addresses. Requires a boundary definition with an owner
  (for example Houston Super Neighborhoods versus ZIP codes) chosen in
  the glossary before any geocoding. ZIP is postal geography, not a
  neighbourhood.
- **Weather**: tows on rainy versus dry days, and similar. Day grain
  only, because most tows have no reported time. Language must state
  correlation, never implied causation.
- **Vehicle mix**: tows by make, model, and year, enriched by VIN
  decoding. Solves the source's numeric make code and missing model.
  Decoded attributes may be published; VINs may not.
- **Tow hotspots**: tows by Towed-From area. Depends on geography above
  and on address normalisation.
- **Status mix**: share of tows by reported status, labelled honestly.
  Current evidence suggests status tracks the reporting path (date-only
  versus timestamped records), so it must not be published as lifecycle
  progress until that is resolved.

### Blocked metrics

- **Time to release** and **release rate**: no released vehicles have
  been observed in sample data, and the 30-day window truncates stays.
  Real only when release data actually appears.
- **Storage cost**: empty in all observed records; no charges are
  published by the source. Probably not answerable from this source.

## 6. Provenance and counting rules

Outside the domain model. How OpenTow observes the towing world through
GovTow, and the rules that keep counts honest:

- The same Tow can appear in many daily query results. Count Tows, never
  records. In sample data, 761 records contained 348 distinct tows.
- Query date is not Tow Date. The source echoes its query window back in
  record fields; those echoes are not attributes of a tow.
- Time is reported for a minority of tows. In samples, 83% had no tow
  time, and that split matched the Towed/Received status split exactly.
- Completeness is checked against the source's record count per query.
- Source records are preserved as received, including out-of-scope and
  undefined fields. Scope decisions live in the model, not the archive.

## 7. Unknowns, explicitly

Marked unknown rather than guessed. No metric may be built on these until
defined from evidence or a domain source:

- Whether Status (Towed, Received) is a lifecycle stage, a reporting
  path, or both; and what other status values exist.
- Disposition vocabulary and the meaning of its values.
- Stolen, blocked, and paid-by-citizen flags: empty in all samples.
- Record type values and their meaning, beyond correlation with status.
- Whether released, auction, or disposed vehicles ever appear, or only
  age out of the 30-day window.
- Make and body-colour code tables. The public site's make list is a
  candidate source for make names; codes need mapping evidence.

## 8. Decision log

1. **Tow identity**: a Tow has OpenTow's own identity; the source towing
   identifier is a monitored reference. Query result rows are not tows.
2. **Tow Date and Tow Time**: Tow Date always known; Tow Time only when
   actually reported, otherwise explicitly unknown. Midnight is not a
   tow time. Received, created, and query dates are different events.
3. **Storage Lot** is the one term everywhere; vehicle storage facility
   is a glossary alias only.
4. **Vehicle identity**: Vehicle is its own entity; VIN primary,
   plate and state fallback; unidentified explicit.
5. **Storage Stay**: defined in the language; separate modelling deferred
   until a transfer, second stay, or release lifecycle is observed.
6. **Owner / lien holder**: out of scope, boundary written above.
7. **Metrics**: core catalog frozen; enrichment metrics proposed and
   gated on source checks; blocked metrics named as blocked.
8. **Attributes by concept** as in section 4. Snapshot/Observation is
   provenance, not a domain entity, and is removed from the model.

## Sources

Find My Towed Car website review, Dec 17, 2026 (search form, results,
vehicle detail records, complaint/contact/about pages; GovTow site for
lifecycle vocabulary). OpenTow repository schema and September 2025 API
samples (761 records, 348 distinct tows) for field presence, identity,
date, status, and completeness evidence.

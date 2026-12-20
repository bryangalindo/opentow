# Conceptual data model

What exists in Houston towing, and what the words mean. No tables,
columns, or pipeline design. The questions OpenTow answers are in
[metrics.md](metrics.md), how OpenTow observes the source is in
[govtow.md](govtow.md), and every decision behind all three is in
[decisions.md](decisions.md).

## 1. Purpose and scope

OpenTow is an analytical view of towing data for Houston, sourced from
Find My Towed Car, powered by GovTow, a service of the Houston Police
Department's Auto Dealers Detail, which regulates storage lots and wreckers.
Every Tow in this model is an HPD-reported tow recorded in GovTow, never
all tows in Houston. The source's own scope rules are in
[govtow.md](govtow.md).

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
| Tow Time | The time of day the tow happened, when actually reported. Otherwise explicitly unknown. What a reported time means is open (govtow.md, Unknowns) | Midnight. A reported 00:00 means time unknown |
| Towed From | The place the vehicle was picked up | The storage lot's address |
| Vehicle | The vehicle that was towed, identified primarily by VIN, with license plate and state as fallback evidence | A license plate alone; plates change and are reissued |
| Vehicle Unidentified | A tow whose vehicle has neither VIN nor plate. Counted in tow totals, and shown as its own group wherever the Vehicle matters | A tow that did not happen |
| Wrecker Company | The company that performed the tow | The storage lot, even when names overlap |
| Storage Lot | The licensed place where a towed vehicle is held. Glossary alias: vehicle storage facility | Wrecker company; a generic location |
| Storage Stay | The period a vehicle is held at a storage lot, from received to released | The tow itself; a stay begins after the tow ends |
| Received | The vehicle arrived at the storage lot. Whether every reported Received is a real arrival is open (govtow.md, Unknowns) | The tow happened |
| Released | The vehicle left the storage lot, as reported by the source | Presumed Released |
| Presumed Released | The vehicle stopped appearing in the source while the source's own rules say it should still be listed. Always labelled as presumed | A reported release; a tow that dropped out once its listing period ended |
| Make | The vehicle's manufacturer, by name | Model. The source carries a make code and no model |
| VIN | Vehicle Identification Number, the vehicle's primary identifier | License plate |
| Double Report | Two or more source records, under different source identifiers, for the same Vehicle at the same Storage Lot on the same Tow Date. Counts as one Tow | A vehicle towed twice; a second tow that day to a different lot |
| Tow Type | Which kind of tow, under Texas law: an Incident Management Tow (police summon a wrecker to an accident or incident) or a Private Property Tow (a parking facility owner authorises it without the vehicle owner's consent). Every GovTow tow is one of the two. Whether the source records which is open (govtow.md, Unknowns) | A guess from the pickup address |
| Period | A stated, inclusive range of Tow Dates. Every metric names its Period | The source's query window; the 30-day search window |
| Share | A count divided by all Tows in the same Period and scope. Tows with an unknown value stay in the denominator | A share of identified tows only |
| Baseline | The typical Tow count for the same day of week over the previous eight weeks | The average of all days |
| Spike | A day whose Tow count is above its Baseline by more than the usual day-to-day swings for that weekday | Wrongdoing. Storms, holidays, and events cause Spikes |
| Pickup Hotspot | A Towed-From place with far more Tows of different Vehicles than a typical place, in a Period | A single home; evidence of wrongdoing |
| Lot Concentration | The Share of a Wrecker Company's Tows that go to one Storage Lot | Ownership, or a reason for the pattern |
| Extra Haul | How much farther a Tow carried a Vehicle than the nearest Storage Lot that could have taken it | The whole trip |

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

- **Tow**: the central event. A Wrecker Company performs it, and it moves
  one Vehicle from one Towed-From Location to one Storage Lot. A tow has
  its own identity in OpenTow; the source's towing identifier is a
  reference to it, assumed one-to-one and monitored (govtow.md, Unknowns).
- **Vehicle**: can be towed many times. Its identity matters for Double
  Reports and vehicle mix.
- **Wrecker Company**: performs many Tows.
- **Storage Lot**: holds many Vehicles over time, each through a Storage
  Stay.
- **Storage Stay**: a Tow creates one at one Storage Lot. Whether it is
  modelled apart from the Tow is deferred until a lot transfer, second
  stay, or release is actually observed.
- **Towed-From Location**: where the tow began. Described by address,
  not yet a place with its own identity.

## 4. Attributes by concept

Conceptual placement only. Which fields exist in the source, and how they
are stored, is a later technical question.

- **Vehicle**: VIN, license plate and state, make, model year.
- **Tow**: Tow Date, Tow Time when known, Towed From, Tow Type when known.
- **Wrecker Company**: name, tow truck license.
- **Storage Lot**: name, address.
- **Storage Stay**: received and released date and time.

Not attributes of any concept: query-window dates, masked VIN, status,
disposition, record type, body colour, stolen / blocked / paid flags,
phone numbers, audit actor identifiers, owner fields. They stay in the
archive. Status, disposition, and record type are used only as evidence
for the unknowns in govtow.md.

## Sources

Texas Occupations Code chapter 2308, checked Dec 20, 2026, for the
incident management and private property tow definitions behind Tow Type.

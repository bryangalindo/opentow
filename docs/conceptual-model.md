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

A term belongs here only if someone who works in Houston towing would
recognise it without knowing how OpenTow gets or counts its data. Terms
for measures are in [metrics.md](metrics.md), section 2. Terms for source
records are in [govtow.md](govtow.md), section 2.

| Term | Means | Does not mean |
|---|---|---|
| Tow | One vehicle being towed once, from a place, by a wrecker company, to a storage lot | The storage that follows |
| Tow Date | The calendar date the tow happened | The date the vehicle was Received |
| Tow Time | The time of day the tow happened. It can be unknown | The time the vehicle was Received |
| Towed From | The place the vehicle was picked up | The storage lot's address |
| Vehicle | The vehicle that was towed, identified primarily by VIN, with license plate and state as fallback evidence | A license plate alone; plates change and are reissued |
| Wrecker Company | The company that performed the tow | The storage lot, even when names overlap |
| Storage Lot | The licensed place where a towed vehicle is held. Alias: vehicle storage facility | Wrecker company; a generic location |
| Storage Stay | The period a vehicle is held at a storage lot, from received to released | The tow itself; a stay begins after the tow ends |
| Received | The vehicle arrived at the storage lot | The tow happened |
| Released | The vehicle left the storage lot | Received |
| Make | The vehicle's manufacturer, by name | Model |
| VIN | Vehicle Identification Number, the vehicle's primary identifier | License plate |
| Tow Type | Which kind of tow, under Texas law: an Incident Management Tow (police summon a wrecker to an accident or incident) or a Private Property Tow (a parking facility owner authorises it without the vehicle owner's consent). Every Tow is one of the two | A guess from the pickup address |

Words that are not OpenTow terms: storage facility as a synonym (alias
only), impound lot, storage location, towing as a countable noun.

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
  its own identity.
- **Vehicle**: can be towed many times, and is the same Vehicle each time.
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

## Sources

Texas Occupations Code chapter 2308, checked Dec 20, 2026, for the
incident management and private property tow definitions behind Tow Type.

# GovTow

How OpenTow observes Houston towing through Find My Towed Car, powered by
GovTow. This sits outside the domain model in
[conceptual-model.md](conceptual-model.md). Anything marked "Deferred" is
parked in [decisions.md](decisions.md).

## 1. Scope rules

Stated by the source, and binding on every measure:

- HPD-reported tows only. Not included: stolen vehicles; tows by City of
  Houston Municipal Courts, Houston Airport System, METRO, Houston
  Independent School District Police, or Harris County Sheriff's Office.
- Vehicles are searchable only within 30 days of tow, and 30 days after
  release. OpenTow observes the source every day and keeps every
  Snapshot (Deferred), so its history starts at its first Snapshot
  and keeps growing. The 30-day window limits when OpenTow can see a tow,
  not how long OpenTow remembers it.
- Therefore "number of towings" in OpenTow always means: number of
  HPD-reported tows recorded in GovTow. Never all tows in Houston.

## 2. Provenance and counting rules

The rules that keep counts honest. Provenance terms (Deferred):
Snapshot (one daily capture of the source), First Seen and Last Seen
(the first and last Snapshots that include a Tow), Aged Out (no
longer returned by the source, with no release reported), Settled (a
Tow Date whose count can no longer grow).

- OpenTow takes one Snapshot of the source each day and keeps every
  Snapshot. The same Tow appears in many Snapshots. Count Tows,
  never records.
- A Tow can be reported late, so new Tows for a Tow Date can appear for
  up to 30 days after it. A Tow Date is Settled once that window has
  passed with no gap in Snapshots long enough to miss a Tow. Missing
  a single day loses nothing.
- A Tow that stops appearing has Aged Out. Aging out is not a release,
  unless the vehicle vanished while the source's rules say it should
  still be listed; then it is Presumed Released.
- When a Tow's reported values change between Snapshots, the latest
  is current and every earlier value is kept. Changes are evidence for
  the unknowns in section 3, such as whether Status moves from Towed to
  Received.
- A Double Report's records become one Tow. Each value is the one its
  records agree on once translated; when they disagree, it is unknown
  (decision 22).
- Query date is not Tow Date. The source echoes its query window back in
  record fields; those echoes are not attributes of a tow.
- Source records are preserved as received, including out-of-scope and
  undefined fields. Scope decisions live in the model, not the archive.
- Snapshot completeness (Deferred; formerly the data completeness
  metric): records received against the source's own record count for
  each query, and days with a complete Snapshot against the days in a
  Period. It says how far to trust a count and is never published as a
  towing metric.
- A reported Tow Time of 00:00 means the time is unknown, not midnight.
- The source carries a make code and no model.
- Source fields that are not attributes of any domain concept:
  query-window dates, masked VIN, status, disposition, record type, body
  colour, stolen / blocked / paid flags, phone numbers, audit actor
  identifiers, owner fields. They stay in the archive. Status,
  disposition, and record type are used only as evidence for the unknowns
  in section 3.

### Source record terms

Words for what the records show. They are not part of the ubiquitous
language.

| Term | Means | Does not mean |
|---|---|---|
| Double Report | Two or more source records, under different source identifiers, for the same Vehicle at the same Storage Lot on the same Tow Date. Counts as one Tow | A vehicle towed twice; a second tow that day to a different lot |
| Vehicle Unidentified | A tow whose vehicle has neither VIN nor plate. Counted in tow totals, and shown as its own group wherever the Vehicle matters | A tow that did not happen |
| Presumed Released | The vehicle stopped appearing in the source while the source's own rules say it should still be listed. Always labelled as presumed | A reported release; a tow that dropped out once its listing period ended |

## 3. Unknowns, explicitly

Marked unknown rather than guessed. No metric may depend on these until
they are defined from evidence or a domain source. Evidence is in
section 4.

- **Tow Type**: whether the source records it. First to resolve, because
  every split by type waits on it. Status (Towed, Received) leans toward
  it but doesn't match it.
- **Tow Time**: whether a reported time is the tow, the arrival at the
  lot, or when the report was entered.
- **Received**: whether it is always a real arrival, or sometimes a
  filled-in default.
- **Source identifier**: whether it is one-to-one with a Tow. OpenTow
  treats it as a reference to a Tow and monitors that. Possible
  Double Reports suggest not. This tests decision 1's assumption
  ([decisions.md](decisions.md)).
- **Status, disposition, record type**: what their values mean. Daily
  history will show whether Status changes over a Tow's life, which
  tells a lifecycle stage apart from a reporting path.
- **Releases**: whether released, auctioned, or disposed vehicles ever
  appear, or only Age Out. Daily history will answer this.
- **Make codes**: the code table. The public site's make list is a
  candidate source.
- **City limits**: whether every Tow is inside Houston.

## 4. Evidence from samples

September 2025 samples: 761 records, 348 distinct Tows, three days. The
numbers will change as observation grows; no definition depends on them.

- **Tow Time**: 290 of 348 Tows (83%) have none, and those are exactly
  the Towed-status Tows. Of the 58 with a time, 35 match Received to the
  minute, 22 are received 1 minute to 2 hours 39 minutes later, and one
  is received a minute before the tow.
- **Received**: all 290 Towed-status Tows carry a Received date equal to
  the Tow Date, at 00:00.
- **Possible Double Reports**: three vehicles each have two source
  identifiers on the same Tow Date at the same lot, with identifiers 4
  to 11 apart. In two pairs one record is date-only and the other
  timestamped; in the third, the records name different wrecker
  companies.
- **Tow Type**: pickups on freeways, highways, and loops are 27 of 58
  Received-status Tows (47%) and 78 of 275 Towed-status Tows with an
  address (28%). 15 Tows have no Towed-From address.
- **Wrecker names**: 125 different names (122 ignoring letter case). 15
  Tows name no wrecker company. Disposition "Towed By" appears on 15
  Tows, 13 of which name no wrecker company.
- **Shared names**: Apple Towing takes vehicles to Apple Towing Co., and
  Expro Auto Towing to Expro Auto Storage.
- **Vehicle identity**: 3 Tows have a plate and no VIN; 3 have neither.
- **City limits**: one pickup is in La Porte.
- **Changes**: no reported value changed for any Tow across the three
  sample days.

## Sources

Find My Towed Car website review, Dec 17, 2026 (search form, results,
vehicle detail records, complaint/contact/about pages; GovTow site for
lifecycle vocabulary). OpenTow repository schema and September 2025 API
samples, checked Dec 20, 2026. HPD news release of Oct 25, 2011
launching Find My Towed Car for non-consent tows.

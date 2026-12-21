# Decisions

Every settled decision behind [conceptual-model.md](conceptual-model.md),
[metrics.md](metrics.md), and [govtow.md](govtow.md), settled with Bryan
Dec 17-21, 2026, one decision at a time. Numbers never change. A decision
that replaces an earlier one says so.

## Log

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
6. **Owner / lien holder**: out of scope, boundary in
   conceptual-model.md.
7. **Metrics**: core catalog frozen; enrichment metrics proposed and
   gated on source checks; blocked metrics named as blocked.
8. **Attributes by concept** as in conceptual-model.md section 4.
   Snapshot/Observation is provenance, not a domain entity, and is
   removed from the model.
9. **Guiding question** (Dec 20): who tows vehicles in Houston, from
   where, to which storage lots, and how concentrated is it? Chosen over
   a broad description of all towing, which loses focus, and no guiding
   question, which leaves the questions unranked.
10. **Double Report** (Dec 20): source records for the same Vehicle, at
    the same Storage Lot, on the same Tow Date, are one Tow. Chosen over
    same Vehicle and date alone, which would merge a real second tow to
    another lot, and trusting the source identifier, which counts some
    tows twice and invents repeat tows.
11. **New terms** (Dec 20): Tow Type, Period, Share, Baseline, Spike,
    Pickup Hotspot, Lot Concentration, Extra Haul. Repeat Tow and
    Re-tow Window were dropped, and the repeat tows metric with them.
12. **Simplification** (Dec 20): the catalog is organised by question,
    with shared defaults and one card per metric, replacing decision 7's
    core, proposed, and blocked grouping. Lot Contact, Status, and
    Disposition leave the language; body colour and the stolen /
    blocked / paid flags leave the attributes; the Status mix metric is
    dropped.
13. **Unknown values** (Dec 20): tows missing a value form their own
    group and stay in every Share's denominator, so Shares add up to
    100% and the gap shows. Chosen over Shares of identified tows, with
    or without a note, which overstate every company.
14. **Spike days** (Dec 20): Baseline is the same weekday over the
    previous eight weeks; a Spike is beyond that weekday's usual
    day-to-day swings, with the exact margin set from real data. Chosen
    over all-history Baselines, slow to notice lasting change; any-day
    Baselines, which flag every busy weekday; and a fixed percentage,
    too sensitive on quiet days.
15. **Area** (Dec 20): Houston Super Neighborhoods, defined by the city
    and known to residents by name. Chosen over ZIP codes, drawn for
    mail delivery, and City Council districts, redrawn after each census.
16. **Calendar** (Dec 20): average Tows per day in each group; US federal
    holidays. Chosen over totals or Shares per group, which mislead when
    groups differ in length, and over City of Houston or Texas state
    holiday lists.
17. **Time in storage** (Dec 20): a release is Released (reported by the
    source) or Presumed Released (the vehicle vanished while it should
    still be listed), always shown apart. Stays are summarised as the
    Share released within 7, 14, and 30 days, with open stays counted as
    "held at least". Storage cost is shown only as a labelled legal
    maximum. Chosen over reported releases only, which may never come,
    and treating every disappearance as a release; and over average or
    median stays, which drop the longest ones.
18. **Unknowns** (Dec 20): Tow Type, Tow Time, Received, and the source
    identifier are open unknowns. No metric relies on them until evidence
    settles them.
19. **Measures and breakdowns** (Dec 20): five measures (Tow count, Lot
    Concentration, Extra Haul, Time in storage, Maximum storage fees)
    and nine breakdowns, with questions ranked as headline, context, or
    storage. Replaces decision 12's one card per metric; a Spike is a
    flag on the day breakdown, and Pickup Hotspots are the top places in
    the pickup place breakdown.
20. **Domain terms only** (Dec 21): the ubiquitous language holds only
    words used in Houston towing. Period, Share, Baseline, Spike, Pickup
    Hotspot, Lot Concentration, and Extra Haul move to metrics.md. Double
    Report, Vehicle Unidentified, and Presumed Released move to
    govtow.md, along with the list of source fields that decision 12
    left out of the attributes. Definitions of the moved terms do not
    change. Replaces decision 11's placement of its terms. Chosen over
    one shared glossary, which mixed towing words with OpenTow's
    calculations and the source's record quirks.
21. **Snapshot** (Dec 21): one daily capture of the source is a Snapshot,
    replacing Observation everywhere outside this log. It is still a
    source record term, not part of the ubiquitous language (decision 8).
    The capture script already used the word. dbt's snapshot feature and
    Kimball's snapshot fact tables are different things, and are named in
    full where they come up.
22. **Double Report values** (Dec 21): a Tow merged from a Double Report
    compares its records' latest values after translation: wrecker names
    through the name-matching seed, normalised addresses, and a 00:00 Tow
    Time as missing. When one distinct value remains, the Tow takes it.
    When the records disagree, the value is unknown and shown as its own
    group, and a test warns if disagreements grow. Chosen over taking
    every value from one record, which guesses which wrecker company is
    right, and over keeping disagreeing records apart, which counts one
    Tow twice and breaks decision 10.

## Deferred (provenance, not conceptual)

- **Daily Snapshot, kept indefinitely**, with the terms Snapshot,
  First Seen, Last Seen, Aged Out, and Settled.
- **Snapshot completeness**, formerly the data completeness metric.
- **Vehicle identifiers over years**: how long real VINs and plates are
  kept. Double Reports need only a consistent stand-in for each Vehicle;
  VIN decoding needs the real VIN once.

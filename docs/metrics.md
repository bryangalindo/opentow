# Metrics

The questions OpenTow answers, the measures that answer them, and the
breakdowns that split them. Domain terms are defined in
[conceptual-model.md](conceptual-model.md), metric terms in section 2, and
source record terms in [govtow.md](govtow.md).

Guiding question: who tows vehicles in Houston, from where, to which
storage lots, and how concentrated is it? OpenTow describes towing. It
does not judge any company, lot, or property.

A measure is what OpenTow counts or calculates. A breakdown is a way to
split a measure. A new question usually needs a new breakdown, not a new
measure.

## 1. Questions

Headline questions answer the guiding question. Context questions
describe the towing around it. Storage questions stand on their own.

| Tier | Question | Answered by | Answerable? |
|---|---|---|---|
| Headline | Who tows, from where, to which lots, and how concentrated is it? | Tow count by wrecker company, storage lot, and pickup place; Lot Concentration; Extra Haul | Companies and lots, yes. Places and distances need geography |
| Headline | Do certain wrecker companies do more tows? | Tow count by wrecker company | Yes, once names are matched |
| Headline | Do wrecker companies have relationships with certain lots? | Lot Concentration | Yes. Shared ownership needs an outside source |
| Headline | Where are vehicles towed from? | Tow count by pickup place and by area | Needs place matching and the area boundaries |
| Context | Are there spikes in tow counts? | Tow count by day, with Spikes flagged | Yes |
| Context | More tows around holidays, or in summer versus winter? | Tow count by calendar | Yes. Seasons after a full year of observation |
| Context | What vehicles are towed? Are older ones towed more? | Tow count by vehicle | Model year, yes. "More" needs vehicles on the road by model year |
| Context | Does weather affect the number of tows? | Tow count by weather | Needs a weather source. Correlation only |
| Storage | How long do vehicles stay in storage lots? | Time in storage | Yes, from reported and presumed releases, shown apart |
| Storage | How much storage cost is accrued? | Maximum storage fees | Only as a labelled legal maximum; actual charges, no |
| None | What time of day are vehicles towed? | None | No (section 5) |

## 2. Defaults

Unless a card says otherwise, a measure:

- counts distinct Tows, never records, with each Double Report counted
  once;
- places a Tow in time by its Tow Date;
- covers any stated Period;
- covers HPD-reported tows recorded in GovTow, all Tow Types together,
  split by Tow Type once the source shows it;
- shows tows with an unknown value as their own group, kept in any
  Share's denominator;
- treats a Tow Date's count as provisional until it is Settled (see
  [govtow.md](govtow.md)), and
  shows a Tow Date that can't be Settled as missing, never zero;
- describes, and never names a single home or private person.

A measure or breakdown that needs an outside source waits until that
source is checked for coverage, cost, licence, and stable definitions.
Each outside source is a separate context that OpenTow conforms to.

### Metric terms

OpenTow's own words for its calculations. They build on the domain terms
but are not part of the ubiquitous language.

| Term | Means | Does not mean |
|---|---|---|
| Period | A stated, inclusive range of Tow Dates. Every metric names its Period | The source's query window; the 30-day search window |
| Share | A count divided by all Tows in the same Period and scope. Tows with an unknown value stay in the denominator | A share of identified tows only |
| Baseline | The typical Tow count for the same day of week over the previous eight weeks | The average of all days |
| Spike | A day whose Tow count is above its Baseline by more than the usual day-to-day swings for that weekday | Wrongdoing. Storms, holidays, and events cause Spikes |
| Pickup Hotspot | A Towed-From place with far more Tows of different Vehicles than a typical place, in a Period | A single home; evidence of wrongdoing |
| Lot Concentration | The Share of a Wrecker Company's Tows that go to one Storage Lot | Ownership, or a reason for the pattern |
| Extra Haul | How much farther a Tow carried a Vehicle than the nearest Storage Lot that could have taken it | The whole trip |

## 3. Measures

Five measures. Each card gives what it counts, the breakdowns it allows,
edge cases, caveats, the definitions it was chosen over, and what it
waits on.

#### Tow count

- **Counts**: distinct Tows, and a group's Share of all Tows in the same
  Period and scope.
- **Breakdowns**: all of section 4.
- **Edge cases**: a Tow seen in three daily query results counts once.
- **Caveats**: covers HPD-reported tows only, never a company's other
  work.
- **Chosen over**: tows by Received date, a different event that may be
  a filled-in default; records by query date, which counts a Tow once per
  Snapshot; Shares without the unknowns, which overstate every group;
  counts alone, which can't compare Periods.

#### Lot Concentration

- **Counts**: for each wrecker company, the Share of its Tows that go to
  its most-used lot; for each lot, the Share of its Tows from its
  most-used company.
- **Breakdowns**: Tow Type, calendar.
- **Caveats**: shared ownership of a wrecker company and a lot is legal
  and common. After an incident tow, the driver may choose the lot. The
  measure shows a relationship and says nothing about why it exists.
- **Chosen over**: one spread score across all lots, which the public
  can't read; the full table of companies by lots, which nobody can read.
- **Waits on**: wrecker name matching; ownership links from a public
  source.

#### Extra Haul

- **Counts**: the Share of Tows whose Extra Haul is above a stated
  distance.
- **Breakdowns**: wrecker company, storage lot, area, Tow Type.
- **Caveats**: the nearer lot may have been full or unable to take that
  vehicle, and after an incident tow the driver chooses. Houston's
  regulated tow rate covers the first 20 miles and adds a charge per mile
  after that, so distance matters to owners.
- **Chosen over**: the Share of tows over 20 miles, which counts long
  trips from the city's edge that couldn't be avoided; average distance
  per company, which hides the long hauls.
- **Waits on**: locating Towed-From places and lots; which lots take
  which vehicles; the distance threshold.

#### Time in storage

- **Counts**: the Share of Storage Stays ending in a release within 7,
  14, and 30 days of Received. A release is either Released or Presumed
  Released, and each is shown separately. A stay with neither counts as
  "held at least" the days it was seen.
- **Breakdowns**: storage lot, wrecker company, Tow Type, vehicle.
- **Edge cases**: a vehicle last seen 30 days after its tow, with no
  release, was held at least 30 days. It was not released on day 30.
- **Caveats**: no reported release appears in the samples, so early
  figures may rest mostly on Presumed Released.
- **Chosen over**: the average or median stay of released vehicles,
  which leaves out the longest stays, the ones that cost owners most.
- **Waits on**: the Received unknown.

#### Maximum storage fees

- **Counts**: for each Storage Stay, the legal maximum daily storage fee
  in force on each day held, added up.
- **Breakdowns**: storage lot, Tow Type.
- **Caveats**: a maximum, never what was charged. The source publishes
  no charges. Tow fees and other permitted fees are left out.
- **Waits on**: Time in storage.

## 4. Breakdowns

#### Day, with Spikes flagged

- **Groups**: each Tow Date. A day is flagged as a Spike when its count
  is beyond the usual swings for that weekday over the previous eight
  weeks.
- **Edge cases**: if Mondays are always busy, an ordinary Monday is not a
  Spike.
- **Caveats**: storms, holidays, and events cause Spikes. Say what
  happened that day when it is known.
- **Chosen over**: a fixed percentage above the average day, which flags
  every busy weekday; the top few days in a Period, which always finds
  spikes.
- **Waits on**: the exact margin, set once real data shows the usual
  swings.

#### Calendar

- **Groups**: day of week, month, season, and US federal holidays,
  compared as average Tows per day in each group.
- **Edge cases**: a month with five Fridays has more Friday tows in total
  than a month with four; averages per day compare them fairly.
- **Caveats**: seasons need a full year observed.
- **Chosen over**: totals or Shares per group, which mislead when groups
  differ in length; City of Houston holidays, which change by year; Texas
  state holidays, several of which state offices keep open with a
  skeleton crew.

#### Wrecker company, storage lot

- **Groups**: each wrecker company; each storage lot.
- **Edge cases**: one company under two spellings counts as two until the
  names are matched, and OpenTow says so. A wrecker company and a
  storage lot with the same name stay two things.
- **Chosen over**: a top-ten ranking, which hides concentration.
- **Waits on**: wrecker name matching.

#### Tow Type

- **Groups**: Incident Management Tow, Private Property Tow, unknown.
- **Waits on**: the Tow Type unknown. Until then, all tows show as one
  group.

#### Pickup place

- **Groups**: each Towed-From place. Pickup Hotspots are the places far
  above a typical place. Only places with many tows of different
  Vehicles are shown.
- **Edge cases**: a stretch of freeway is a place too. Tow Type, once
  known, separates freeway incidents from private lots.
- **Caveats**: large apartment complexes and shopping centres have more
  cars.
- **Chosen over**: tows per neighbourhood, which hides the one place
  behind a pattern. Tows per parking space would be fairer, and needs
  property size from an outside source.
- **Waits on**: matching one place written many ways.

#### Area

- **Groups**: Houston Super Neighborhoods, which the city defines and
  residents know by name.
- **Chosen over**: ZIP codes, drawn for mail delivery; City Council
  districts, redrawn after each census.
- **Waits on**: locating Towed-From places within areas.

#### Vehicle

- **Groups**: model year, make, model.
- **Caveats**: "towed more" needs the number of vehicles on the road by
  model year. Without it, OpenTow only shows which vehicles are common.
  Decoded attributes may be published; VINs may not.
- **Waits on**: VIN decoding for make and model; vehicles on the road by
  model year. Model year alone is available now.

#### Weather

- **Groups**: wet and dry days, and similar, by day only, because most
  tows have no reported time.
- **Caveats**: shows whether rain and tow counts move together, never
  that rain causes tows.
- **Waits on**: a weather source.

## 5. Not answerable from GovTow

- **Time of day**: most tows have no Tow Time, and reported times may be
  arrival times.

## Sources

Checked Dec 20, 2026: TDLR consumer towing information and 16 Tex. Admin.
Code 85.722 (maximum storage fees); City of Houston Motorist Bill of
Rights, revised Dec 12, 2025; HPD Auto Dealers Detail towed vehicles FAQ
(the 20-mile tow rate).

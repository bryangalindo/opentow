# V1 data sources

Checked Dec 20, 2026. This is the short list OpenTow will pull for
v1. We verified the technical details by pulling each source into a
local prototype. The full survey of 47 possible sources,
including the ones we skipped and why, is in
[data-sources.md](data-sources.md). Measures are defined in
[metrics.md](metrics.md) and terms in
[conceptual-model.md](conceptual-model.md).

## Scope

V1 counts HPD-reported tows as listed by GovTow. That is the core,
and every measure rests on it. The other sources below add identity,
place, price caps, or context. None of them creates tow counts.

Counts from this data never mean all Houston tows. GovTow excludes
stolen vehicles and tows by Municipal Courts, the Houston Airport
System, METRO, HISD Police, and the Harris County Sheriff, and it
says nothing about private-property, consent, motor-club, or
repossession tows. V1 does not chase those. There is no records
request to HPD and no Harris County feed in v1. Both can be revisited
after the core works.

## The v1 list

| Source | Role in v1 | Cadence |
|---|---|---|
| GovTow public search (FindMyTowedCar.com) | Core. The Tow, Wrecker Company, Storage Lot, pickup place as text, vehicle year and make code | Daily capture, repeat passes |
| TDLR tow and storage inquiry | Storage Lot and Wrecker Company identity, addresses, certificate status | Monthly snapshot |
| Texas Comptroller entity data | Legal entity identity and status behind company names | Monthly, or when a new name appears |
| Geocodio | Coordinates for pickup places and Storage Lots, feeding Extra Haul | As new addresses appear, deduped |
| Rate caps and ordinances | Maximum storage fees, tow-rate context | By hand when rates change |
| Census geography and ACS | Area boundaries, population denominators | Yearly |
| City of Houston GIS | Super Neighborhood boundaries for Area | When boundaries change |
| Routing (OSRM) | Road distance for Extra Haul | Per new address pair, cached |
| NHTSA vPIC | Make and model from VIN, decoded attributes only | Per new vehicle, cached |
| TxDOT CRIS | Crash context. Account exists, test extract submitted Dec 20, 2026 | Quarterly snapshot, not core |

Context sources already pulled in the prototype, kept for later
breakdowns rather than v1 measures: Houston 311, weather
(Open-Meteo), USGS gauges, TranStar RSS, HPD NIBRS aggregates,
auction lists, TDLR complaint statistics, NHTSA recalls and
complaints, LEHD jobs, TxDOT traffic counts, holidays, Wayback
snapshot inventory, and OpenStreetMap points of interest. Their pull
details are in the prototype table in
[data-sources.md](data-sources.md).

## GovTow public search

Base URL: `https://api.govtow.com/HPDFMTC/`. No auth. The endpoint
was found in the FindMyTowedCar.com Angular bundle. It is
undocumented, with no published terms, rate limit, or stability
promise.

- `Vehicle/GetVehicleSearch`: advanced search. We sent
  `towedToDate` only, with `pageSize` 20, the site default.
  `pageSize` 100 returned worse coverage.
- `Complaint/GetMake`, `Complaint/GetYear`,
  `Complaint/GetComplainType`: code lists. 95 makes, 21 years, 3
  complaint types. The make on a tow record is the numeric
  `Make_Id` from this list.
- `Vehicle/GetRates?TowingId=`: fee estimate for one tow. Of 10
  sampled tows, 1 returned an estimate and 9 returned HTTP 500. Not
  a charges feed.

One record is one listed tow. Key fields: `Towing_Id` (source
reference, not OpenTow's Tow identity), tow date, tow time when
reported (00:00 means unknown), Wrecker Company name as text,
Storage Lot name and address as text, pickup place as text
(`Towed_Street_Name`), vehicle year and `Make_Id`, status, and
disposition. Plates and VINs are populated on every row. They stay
in the private raw archive and never enter this repo or the site.
Owner fields were empty in the prototype window, as were storage
cost and days.

Coverage and traps:

- Listings cover roughly the past 30 days. A missed capture day
  cannot be recovered later, which is why daily capture comes
  before everything else in the roadmap.
- Ordering shifts between requests. On Dec 20, 2026 the source
  reported a recordcount of 769. One pass over all pages returned
  607 distinct tows. Three passes unioned on distinct `Towing_Id`
  values reached 758, or 98.6%. Capture has to repeat passes until
  the distinct count stops growing, and completeness is measured on
  distinct IDs, never on rows received.
- The prototype window (Dec 18 to 20, 2026) was all status
  Received, with no releases. Time in storage will rest mostly on
  tows ageing out of the listing, labelled as presumed released,
  until a source shows actual release.

Feeds: Tow count directly. Wrecker Company and Storage Lot
breakdowns as names until identity matching lands. Pickup place and
vehicle breakdowns as text and codes. Time in storage in part.

## TDLR tow and storage inquiry

Base URL: `https://www.tdlr.texas.gov/tools_search/`. No auth, no
account. This is the Texas Department of Licensing and Regulation
company inquiry, a legacy server-rendered form. There is no JSON
API. Robots rules do not cover `/tools_search/`, and TDLR policy
allows copying with attribution.

How it pulls:

- Search is single-choice: company name, TDLR number, city, or ZIP,
  with certificate status and company type filters. We searched
  city Houston, status Active, once per company type.
- Results paginate 20 per page over GET, for example
  `mccs_search_process.asp?page=2&stype=city&ls_temp=Houston&ls_carrier_type= vsf&ls_cert_status=A`
  (the space before `vsf` is as the site renders it). A
  `pagenobreak=true` variant returns all rows on one page.
- Detail pages are GET `mccs_display.asp?mcrnumber=<number>`, for
  example a number ending in `VSF` for a storage facility.

One record is one certificated company or facility. Fields: name,
DBA, owner or officer name, phone, certificate status, capacity
for storage facilities, mailing address, and physical address.
Owner names and phone numbers are personal data. They stay local
and out of this repo.

Dec 20, 2026 pull: 97 active Houston vehicle storage facilities
with all details, and 408 active tow truck companies with details
capped at 300. Addresses were present on every detail pulled.

Matching against GovTow names, exact after normalising case,
punctuation, and company suffixes: Storage Lots 34 of 37, Wrecker
Companies 76 of 160. With loose token overlap: lots 37 of 37,
wreckers 130 of 160. This is the lot registry the TDLR Socrata
dataset turned out not to be. That dataset
(`data.texas.gov/resource/7358-krk7.json`) holds 3,295 Harris
tow-operator licences, has no storage-facility licence type, and
carries an address or phone on 6 rows. It stays a licence-status
reference only.

Trap: filed fee schedules are empty. No storage facility and 37 of
300 tow companies offered one, and the 10 we followed were identical
boilerplate with no amounts. Schedules have not been filed with TDLR
since 2011, so this source says nothing about prices.

Feeds: Storage Lot and Wrecker Company identity and addresses,
which Lot Concentration waits on, and lot addresses for geocoding.

## Texas Comptroller entity data

Two routes, both free.

Socrata: `https://data.texas.gov/resource/7358-krk7.json` is TDLR.
The Comptroller dataset is Active Franchise Taxpayers at
`https://data.texas.gov/resource/9cir-efmm.json`, no key needed for
ordinary queries. A Harris County slice filtered on names containing
tow, wrecker, storage, or collision returned 4,250 entities out of
558,541 Harris entities. NAICS was useless as a filter.

Public-data API: base
`https://api.comptroller.texas.gov/public-data/v1/public/`. Needs a
free Tax Accounts API key, created in a Comptroller account and sent
as the `x-api-key` header. The key stays in secure storage, never in
this repo.

- `GET franchise-tax-list?name=<name>`: search by name. Also accepts
  `fileNumber` and `taxpayerId`. Returns name, taxpayer ID, and
  mailing ZIP.
- `GET franchise-tax/<11-digit taxpayerId>`: details. DBA name,
  registered agent and office, officers, Secretary of State file
  number and registration status, right-to-transact status, mailing
  address. Fields can be null, and entities can be inactive or
  ended.

One record is one legal entity. The join to OpenTow is by company
name, and the search is strict phrase matching. Trailing INC and
spaced initials return nothing. Stripping suffixes and punctuation
from the query fixed most misses.

Measured Dec 20, 2026 across all 196 GovTow role-names (160 Wrecker
Company, 37 Storage Lot, 1 in both), about one request a second,
every call HTTP 200:

- Exact-or-loose legal-name match: wreckers 73 of 160, lots 11 of
  37, searching names as-is. After the normalised retry, wreckers
  97 of 160 and lots 15 of 37.
- Unioning with TDLR covers 152 of 160 wrecker names on exact
  matches alone, 91.5% weighted by tows.
- DBA name was present on 1 of 93 detailed entities and matched
  nothing. GovTow names are not explained by DBA records.
- Status matters. Only 57 of 93 detailed entities were active on
  right-to-transact. An exact name match often points at an ended
  or forfeited entity, so status belongs in the match rule.
- A few loose matches were false friends in other cities. Loose
  matches need a human look before they count.

Feeds: legal identity and status behind Wrecker Company and Storage
Lot names, and shared-ownership hints through registered agent and
officers. Lot Concentration interpretation waits on this.

## Geocodio

Base URL: `https://api.geocod.io/v2.2/`. Auth is an API key sent as
the `api_key` query parameter. The free Pay As You Go plan includes
2,500 lookups a day with no card on file. Overage is $1 per 1,000
lookups. Results may be stored permanently, which is why this
geocoder won over the others. The key stays in secure storage.

- `GET geocode?q=<address>`: one address.
- `GET reverse?q=<lat,lng>`: one coordinate pair. Implemented in
  the prototype helper, untested.
- `POST geocode` with a JSON array of address strings: batch. Every
  address counts as one lookup.

One record is one geocoded address. Fields we keep: latitude,
longitude, `accuracy`, `accuracy_type` (rooftop,
range_interpolation, street_center, nearest_rooftop_match, place,
intersection), `match_type`, formatted address, and source. Keep
the accuracy fields: a place-level match is a neighbourhood
centroid, not the lot.

Measured Dec 20, 2026 on the prototype: 705 distinct pickup places
and 37 Storage Lot addresses, 742 after dedupe, all matched.
Pickup places were 56% rooftop and 77% at accuracy 0.9 or better.
Storage Lots were 34 of 37 rooftop. Weak matches came from typos in
the source text and freeway descriptions. Four pickup places
geocoded out of state, two of them to Hawaii on a truncated city
name. The pipeline needs an accuracy floor and a state check before
any distance math.

Straight-line preview, pickup place to Storage Lot, on 633 tows
where both ends scored accuracy 0.8 or better: median 4.69 miles,
90th percentile 12.02 miles, 15.5% over 10 miles. Straight-line
understates road distance, so Extra Haul still needs routing.

Traps: dedupe addresses before spending lookups, since the same lot
and street recur constantly. A 739-address batch timed out in our
helper at 60 seconds and may have spent lookups server-side. Chunks
of 100 worked cleanly. Billing has a usage-limit setting that can
cap spend at the free allowance.

Feeds: Extra Haul, and Area assignment for pickup places.

## Rate caps and ordinances

No API. Published tables and PDFs, entered by hand when rates
change. The prototype seed holds 23 rows parsed live on Dec 20,
2026.

- TDLR vehicle storage facility caps: daily storage $22.85 for
  vehicles 25 feet or under, $39.99 over 25 feet, impound fee
  $22.85, notification fee $50. 2023 biennial adjustment.
- Houston and Harris County tow rates: $232 plus $4.64 a mile,
  per the HPD FAQ and the county's approved rates.

Trap: Houston's Motorist Bill of Rights PDF still says $225.50 plus
$4.51 a mile. It is stale against the FAQ and county rates. No
separate Houston storage cap was found, so the state caps govern
storage.

Feeds: Maximum storage fees. That measure is the legal maximum for
the stay, never what anyone was charged.

## Census, Houston GIS, routing, vehicle decoding

These pulled cleanly in the first prototype pass and need little
care.

- Census TIGERweb and ACS: tract boundaries and population.
  `api.census.gov` now requires a free key. ACS tract population
  tied out exactly against Census Reporter, which works keyless.
  Yearly refresh. Feeds Area denominators.
- Census Geocoder: free, no key, batches up to 10,000. Matched 6 of
  6 clean addresses with tract codes. Coordinates are interpolated
  along street segments. Kept as a fallback and for census geography
  on an address.
- City of Houston GIS: Super Neighborhood boundaries, 88 areas,
  GeoJSON over ArcGIS REST. H-GAC publishes ACS demographics by
  super neighborhood. Feeds Area.
- OSRM routing: public demo server returned distance and duration
  for sampled routes. Demo terms apply, so v1 either self-hosts or
  caches routes per address pair and stays well inside fair use.
  Feeds Extra Haul road distance.
- NHTSA vPIC: free, no key. `GetAllMakes` returned 12,491 makes.
  VIN decoding is per VIN or in batches of 50. Decoded attributes
  may be published. VINs may not. Feeds the vehicle breakdown.

## TxDOT CRIS crash data

Context only, quarterly snapshot, not v1 core. It answers what
GovTow cannot for the crash subset: crash time of day, severity,
contributing factors, and the Vehicle Towed By and Vehicle Towed To
fields. There is no shared ID with GovTow, so joins are aggregate,
not row-level truth.

Two routes, both checked Dec 20, 2026:

Public Query Builder, no account:
`https://cris.dot.state.tx.us/public/Query/app/home`. Harris County
and Houston are selectable, crash years run 2016 to 2026, and
results can be viewed for 1 to 75,000 matches. A test query for
Harris County, November 2026, returned 11,079 crashes. The
attribute list offers about 260 columns, including latitude and
longitude and the tow fields, with export from the browser grid.
Avoid the VIN and driver-licence columns in any export. The entered
date range displayed shifted by timezone, so month boundaries need
care.

Its background requests go to same-origin paths under
`/public/Query/rest/`. Read-only GETs work without auth:
`rest/querybuilderdata` (332 query fields and limits),
`rest/crisfieldsmetadata` (code tables; Harris is county 101,
Houston is city 208), `rest/messages`, `rest/disclaimer`,
`rest/listtopqueries`, and `rest/loadquery`. Query execution POSTs
(`rest/crashunitpersoncount`, `rest/queryresultretrival`) are gated
by a browser fingerprint and reCAPTCHA session. We did not bypass
that, and v1 will not build on replayed session tokens.

Registered public extract: self-registration at cris.txdot.gov,
choosing "I only use CRIS to download Interface Requests", then
Create An Account. Registration and login pages return 403 to cloud
IPs, so this runs from a browser TxDOT accepts. Sign-in takes a
password plus a second method. The extract wizard offers Public
type, CSV format, location by city, county, district, or roadway,
crash or process dates within 2016 to 2026, and a Run Daily
recurring option. Each extract needs a 16-plus-character password
to open the file. Accounts are deleted after 30 days without a
login.

Status: account created and a test extract submitted Dec 20, 2026
(Houston, crash dates Jan 1 to Dec 20, 2026, one-time). TxDOT says
fulfilment can take up to 7 business days and emails on completion.
TxDOT also posted a reprocessing notice on Nov 17, 2026 saying
crash records would be in-flight for about 4 weeks, so numbers
pulled now are unstable.

## What is still missing

Four things no v1 source provides:

- Tow Type. GovTow does not label why a vehicle was towed. CRIS
  covers the crash subset only.
- Actual charges. Rate caps give the legal maximum. What owners
  paid sits with operators and owners.
- True release time. Listings ageing out gives presumed release,
  not the day the owner picked the vehicle up.
- History before daily capture starts. GovTow lists about 30 days.
  Anything older needs a records request or a direct feed, and v1
  includes neither.

The skipped sources and their reasons stay in
[data-sources.md](data-sources.md): direct GovTow or HPD feeds,
records requests, Harris County and other agencies, Tow and Go,
operators and tow platforms, motor clubs and repossession,
Secretary of State filings at $1 a search, Google Places and Yelp
under caching terms, address validation subscriptions, NICB at
about 5 lookups a day, NMVTIS per-VIN pricing, commercial VIN APIs,
and TxDMV title records under DPPA restrictions. Owner data is out
of scope in every case.

## Catalog status

The 47-source catalog after the Dec 20, 2026 passes: 21 pulled, 8
partial, 18 skipped. It started the day at 13 pulled, 4 partial, 30
skipped. The second pass prototyped the skipped sources that turned
out to be free with no account. Geocodio then moved commercial
geocoders from skipped to pulled, and CRIS moved from skipped to
partial with the account created and the test extract submitted.

Partial means pulled with a hole: complaints and tow hearings,
HCAD parcels, vehicles on the road by model year, NHTSA and EPA,
flood gauges, TranStar live feed, 311 and parking citations, and
CRIS until the first extract lands.

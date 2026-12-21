# Data sources

Every place OpenTow could get data, checked Dec 20, 2026, with what
each source costs, how hard it is to pull on a schedule, and which
measures and breakdowns in [metrics.md](metrics.md) it feeds. The sources chosen for v1, with
verified endpoints, limits, and match rates, are in
[v1-sources.md](v1-sources.md).

Difficulty means difficulty of getting the data repeatedly, not once:

- **Easy** (green): documented API or file download. A scheduled job
  can pull it.
- **Medium** (amber): undocumented endpoint, scrape, or PDF parsing.
  It works until the site changes.
- **Hard** (red): negotiation, records requests, restricted access, or
  per-record pricing that does not scale.

Cost is as of Dec 20, 2026. "Unknown" means no public price was found.

![Map of data sources to metrics, coloured by difficulty](data-sources-map.svg)

Filled dots feed a measure directly. Hollow dots are partial or
context only. The map groups some sources that the tables below list
separately.

## Core tow events

The Tow itself. Every measure needs this, and it is where the hard
sources are.

| Source | Feeds | Cost | Difficulty |
|---|---|---|---|
| FindMyTowedCar.com / GovTow public search (current source) | Tow count; company and lot; pickup place as text; model year; time in storage in part | Free | Medium. Scheduled pulls are proven possible from the September 2025 samples, but the endpoint is undocumented, with no published terms, rate limit, or stability promise. Completeness rests on the source's own record count. |
| GovTow / UR International direct feed | Tow count; Tow Type; time in storage; actual charges; definitions for Status and Disposition | Unknown, contract only | Hard to get, easy to run if they provide an API, file export, or scheduled report. GovTow covers dispatch through retrieval or auction for agency customers, with citizen portals and claimed CAD/RMS integrations. No public developer API or pricing found. |
| HPD Auto Dealers Detail direct export | Same as GovTow, plus history older than 30 days and code tables | Unknown; free if they agree, or staff-time charges | Hard. No public bulk dataset or developer API found. |
| Texas Public Information Act requests | Historical backfill; Tow Type, release, and charge fields if they exist; contracts; complaint logs; rotation lists | Often free or low for electronic records. Allowable charges include $15/hour labor and $28.50/hour programming, with an itemised estimate required over $40 | Hard for scheduling. Texas has no standing-request right, so recurring data means repeat requests. Good for one-time backfill and definitions, poor as a daily pipeline. |
| FindMyTowedCar.org, Harris County Sheriff | Tow count beyond HPD scope; approximate fees | Free | Medium. Launched Nov 3, 2025 for unincorporated Harris County, searchable by plate, VIN, or date and location. Listings come down once the vehicle is released, so its lifecycle differs from the Houston site. Adding it changes the scope, so counts would need a jurisdiction split. |
| Other agencies, one by one: Municipal Courts, Houston Airport System, METRO Police, HISD Police, constable precincts, TxDPS, incorporated suburbs | Tow count beyond HPD scope | Free lookups where they exist, otherwise records-request cost | Hard. No common API. Several appear to have no public tow search at all. This is the only route to anything near "all Houston-area tows." |
| Houston Tow and Go / H-GAC incident data | Freeway clearance context; spike explanations | Unknown; likely free through H-GAC, TxDOT, or a records request | Hard to get. H-GAC manages the program and holds a multi-year incident dataset used in its own analysis. No public download found. A different population from storage-lot tows. |
| Wrecker companies and storage lots directly | Tow Type; time in storage; actual charges; which vehicles a lot can take | Unknown, per operator | Hard. Coverage would be partial and self-selected, and every operator's system differs. |
| Tow-management platforms: Towbook, Autura TOPS and Dispatch Anywhere, AutoReturn | Same as operator records, in one system per operator | Quote only | Hard. Access belongs to the operator or agency customer. These hold police, private-property, and motor-club calls, impound inventory, charges, holds, releases, and auctions. |
| Motor clubs, insurers, lenders and repossession | Consent and repo tows | Commercial contract, unknown | Hard, heavily restricted. A different domain from non-consent tows. |
| Auction lists: HPD, Harris County Sheriff, GovTow auction platform | Disposition for unclaimed vehicles; the far end of time in storage | Free to read | Medium. PDFs and pages that change per sale. Needs parsing and matching back to tows without publishing VINs or plates. |
| Complaints and tow hearings: TDLR, HPD Auto Dealers, Justice Court filings | Company and lot quality context | Free for published statistics; records-request cost for case records | Medium for published PDFs, hard for case records. |
| Crowdsourced reports from owners | Actual amount paid; actual time to release | Hosting only | Easy to collect, hard to trust. Biased and sparse. |
| Scraping services and aggregators | Whatever the underlying public page shows | Usage based, usually small | Easy to connect, medium to trust. Their breakage and terms risk become OpenTow's, with no completeness promise. |
| Wayback Machine | Historical snapshots of public pages | Free | Medium. Coverage is whatever was crawled. Spot history, not a series. |

## Wrecker company and storage lot reference data

Name matching, shared ownership, and lot identity. Lot Concentration
waits on this.

| Source | Feeds | Cost | Difficulty |
|---|---|---|---|
| TDLR licence registry, Texas Open Data (Socrata) | Company and lot identity, address, phone, licence status and expiry; owner names for shared-ownership links | Free | Easy. A queryable API, unlike TDLR's form-only tow and storage lookup. |
| TDLR tow and storage lookup, filed fee schedules | Certificate status; non-consent fee schedules by company | Free | Medium. Form search, no public API found. |
| City of Houston and Harris County rate ordinances, Motorist Bill of Rights | Maximum storage fees; tow-rate context for Extra Haul | Free PDFs | Easy to medium. Scrape or enter by hand when rates change. |
| Texas Comptroller taxable-entity data | Legal entity identity and status; alias resolution | Free | Easy. Open data and a public API. |
| Texas Secretary of State filings (SOSPortal) | Formation, registered agent, filing history; ownership links | $1 per search; bulk register about $1,350 | Medium to hard. No official public API. |
| Google Places, Yelp, Foursquare | Lot and wrecker hours, phone, website, ratings | Google search $32 per 1,000 calls after 5,000 free a month, with no caching except place IDs. Yelp from $229 a month, 24-hour cache limit | Easy to connect. The limit is storage terms, not the connection. |
| OpenStreetMap points of interest | Lot and wrecker locations, parking areas | Free, ODbL | Easy to medium. Coverage of storage lots is uneven. |
| Harris County Appraisal District parcels | Parcel and land use for lots and pickup places; property size for pickup-place fairness | Free | Easy to medium. Large files on appraisal cycles, or ArcGIS services. |

## Geography

Pickup place, Area, and Extra Haul all wait on locating places.

| Source | Feeds | Cost | Difficulty |
|---|---|---|---|
| City of Houston GIS open data | Super Neighborhood boundaries for Area; council districts; ZIP codes; police beats | Free | Easy. GeoJSON, CSV, and ArcGIS REST. Pull when boundaries change. |
| Harris County GIS and H-GAC regional GIS | Precincts, municipal boundaries, watersheds | Free | Easy to medium. Layer quality and vintage vary. |
| Census TIGER/Line, TIGERweb, ACS | Tract and block-group boundaries; population denominators | Free | Easy. TIGERweb needs no key; ACS uses a free API key. Annual refresh. |
| Census Geocoder | Pickup-place and lot coordinates, plus census geography | Free, no key, batches up to 10,000 addresses | Easy. Coordinates are interpolated along street segments, not rooftop. Match quality on messy tow addresses is untested. |
| OpenStreetMap Nominatim | Geocoding; place and road context | Free | Easy to connect, medium to hard at volume. The public instance allows 1 request a second per application and throttles recurring bulk work to 4 requests a minute. Heavy use means self-hosting. |
| Commercial geocoders: Geocodio, Mapbox, HERE, Google, Smarty, OpenCage, Geoapify | Geocoding, some with rooftop accuracy | Geocodio $1 per 1,000 after 2,500 free a day. Mapbox permanent storage $5 per 1,000. Google $5 per 1,000 after 10,000 free a month, with storage limits | Easy. We picked Geocodio for v1 because results may be stored permanently and the free tier covers deduped addresses. See [v1-sources.md](v1-sources.md). |
| Address validation: USPS, Smarty, Melissa | Standardised addresses before geocoding | Subscription; Smarty rooftop plans from about $125 a month | Easy. Only worth it if address quality blocks geocoding. |
| Routing: OSRM, OpenRouteService, Mapbox Directions, Google Routes | Extra Haul distance from pickup place to lot, and to nearer lots | OSRM free if self-hosted. Commercial routing is per-request with free tiers | Easy to medium. Straight-line distance needs no source; road distance does. |

## Vehicle data

Vehicle breakdowns, and the denominator for "towed more."

| Source | Feeds | Cost | Difficulty |
|---|---|---|---|
| NHTSA vPIC VIN decoder | Make and model from VIN, solving the source's numeric make code | Free, no key, batches of 50 VINs; standalone database for bulk | Easy. Cache by VIN. Decoded attributes may be published; VINs may not. |
| GovTow site make list | Make-code mapping | Free | Medium. Scrape and check against observed codes. |
| Vehicles on the road by model year: TxDMV registration aggregates, FHWA, S&P Global Mobility / Experian vehicles-in-operation | Denominator for vehicle mix | Public aggregates free; commercial vehicles-in-operation data is quote based | Medium to hard. Texas-level or national mix may not match Houston. |
| NHTSA recalls and complaints, EPA fuel economy | Vehicle context by make, model, year | Free | Easy. Optional. |
| NICB VINCheck | Stolen or salvage flag check | Free, about 5 lookups a day | Hard at volume. A spot check on what the stolen flag means, not a pipeline. |
| NMVTIS through approved providers | Title brands, salvage and junk history, odometer | Single reports from about $9.99; bulk is quote based | Hard. Per-VIN pricing does not scale to every tow. A sample at most. |
| Commercial VIN and plate APIs | Specs, history, plate-to-VIN for vehicles with no VIN | Per call or subscription, quote based for bulk | Easy to medium technically. Terms and accuracy vary. |
| TxDMV title and registration records | Plate, VIN, owner, lien holder; registration status | Contract based, unknown | Hard. Restricted under the DPPA and Texas law to permitted uses, with an application and data-use agreement. Owner data is out of OpenTow's scope. |

## Context

Explains spikes and patterns. None of this creates tow counts.

| Source | Feeds | Cost | Difficulty |
|---|---|---|---|
| Weather: NOAA NCEI and GHCN-Daily, Iowa Environmental Mesonet, Open-Meteo, commercial weather APIs | Weather breakdown, wet versus dry days | Free. NCEI needs a free token, 5 requests a second and 10,000 a day. Open-Meteo historical data is free for non-commercial use | Easy. Station choice and day boundary matter more than cost. |
| Flood: Harris County Flood Control gauges, FEMA floodplain, USGS gauges | Flood-day spike explanations; flood-prone pickup areas | Free | Easy to medium. Live feeds are easier than historical archives. |
| Houston TranStar feeds | Freeway incidents, lane closures, speeds; spike and Tow Type context | Free, live-feed access by contacting TranStar | Medium. XML, JSON, and RSS updated about once a minute. OpenTow would have to archive it to have history, and gaps in that archive could not be filled later. |
| TxDOT CRIS crash data | Crash context for incident tows | Free public extracts after one-time registration; single crash reports $6 | Medium. Checked Dec 20, 2026: the public Query Builder works without an account up to 75,000 matches, query POSTs are fingerprint-gated, and the registered extract is CSV by city with a Run Daily option. We created an account and submitted a test extract. It is a quarterly snapshot, not v1 core. See [v1-sources.md](v1-sources.md). |
| HPD monthly NIBRS crime data | Area context, stolen-vehicle context | Free | Easy to medium. Monthly spreadsheet by beat and block range. |
| City of Houston 311 and parking citations | Parking-enforcement and complaint context for pickup places | Free | Easy to medium. The 311 layer is a moving subset, so history must be archived. Citations are a published dataset. |
| Calendar and events: federal holidays, school calendars, sports and major events, road-work permits | Calendar breakdown; spike explanations | Free to low; event APIs have free tiers | Easy. The date dimension itself needs no source. |
| Denominators: ACS population, LEHD jobs, TxDOT traffic counts | Rates per capita, per job, or per traffic volume instead of raw counts | Free | Easy, annual. |

## What this adds up to

Almost every enrichment source is free or close to it at OpenTow's
volume, and most are easy scheduled pulls. The hard part is the tow
event itself: a public search endpoint today, a vendor or agency
agreement if that ever opens, and records requests for history and
definitions. Two findings change the picture since the September 2025
samples. Harris County now runs its own lookup with a different
release rule, so it is not a drop-in second feed. Each measure that
waits on outside data also waits on a different source. Lot
Concentration needs ownership records. Extra Haul needs geocoding and
routing. Area needs Super Neighborhood boundaries. Vehicle mix needs
VIN decoding and a vehicles-on-the-road denominator. Weather needs a
weather feed. Actual charges need operator or owner records that no
public source publishes.

## How the prototype pulled each source

On Dec 20, 2026 I pulled every free, no-key source into a local
DuckDB prototype: 13 pulled, 4 partial, 30 skipped. The skipped
ones are the contract, records-request, paid, and restricted rows
in the tables above. What follows is what each pull was, so the
difficulty ratings rest on evidence. The puller is in
[`prototype/pull.py`](../prototype/pull.py).

| Source | Type | How it was pulled | Result |
|---|---|---|---|
| FindMyTowedCar.com / GovTow | Undocumented JSON API | `api.govtow.com/HPDFMTC/Vehicle/GetVehicleSearch`, advanced search with `towedToDate` only, pageSize 20, no auth. Endpoint found in the site's Angular bundle | 769 recordcount, but ordering is unstable between requests: one pass over all pages gave 607 distinct tows, three passes unioned to 758. Window is about 3 days, all status Received. Completeness has to count distinct Towing_Ids across repeat passes |
| GovTow make/year/complaint lists | Undocumented JSON API | `Complaint/GetMake`, `GetYear`, `GetComplainType` on the same API | 95 makes, 21 years, 3 complaint types. Make in tow records is the numeric Make_Id from this list |
| GovTow rates | Undocumented JSON API | `Vehicle/GetRates?TowingId=` for 10 sampled tows | 1 returned an estimate ($305.74 day one: $232 tow, $22.85 storage, $22.85 impound, $24.26 city fee), 9 returned HTTP 500. Not a reliable charges feed as-is |
| FindMyTowedCar.org, Harris County | Blazor web app | Homepage inspected only | Behind reCAPTCHA. Not scraped, so this is harder than medium for scheduled pulls |
| TDLR licence registry | Socrata API | `data.texas.gov/resource/7358-krk7.json`, filtered to Harris County and licence types matching tow/storage | 3,295 tow-operator licences. No vehicle-storage-facility licence type exists in the dataset, business address and phone are populated on 6 rows, and exact-name matching against GovTow wrecker companies matched 0 of 128. This does not solve lot identity |
| City of Houston GIS | ArcGIS REST | Super Neighborhoods FeatureServer query, GeoJSON | 88 boundaries with geometry |
| H-GAC regional GIS | ArcGIS REST | SuperNeighborhood ACS MapServer query, attributes only | 88 rows of ACS 2023 population and demographics by super neighborhood |
| Census TIGERweb | ArcGIS REST | Tract layer query, Harris County, attributes only | 1,115 tracts |
| Census ACS | Keyed JSON API | `api.census.gov/data/2024/acs/acs5`, tract/place/county, population, households, median income, housing units | 1,117 rows. A key is now required; activation took minutes to propagate. Tract population ties out exactly against Census Reporter (4,838,303), which also works keyless |
| Census Geocoder | JSON API, no key | One-line address endpoint, 6 TDLR business addresses | 6 of 6 matched, with tract GEOID. Clean addresses only; GovTow lot addresses are messier |
| OpenStreetMap Nominatim | JSON API, no key | Search endpoint, 5 addresses at 1 request/second | 3 of 5 matched; suite addresses missed |
| OpenStreetMap POIs | Overpass API | Name contains tow/towing as a word, Houston bounding box | 13 places, 2 of them streets. Not a lot registry |
| Routing (OSRM) | JSON API, no key | Public demo server, 5 lot-to-downtown routes | Distance and duration returned. Demo server terms apply |
| NHTSA vPIC | JSON API, no key | `GetAllMakes` | 12,491 makes. Decoding is per VIN or batch; not exercised |
| Houston 311 | ArcGIS REST | Recent service-requests FeatureServer, latest 1,000 | Cases already carry super neighborhood, council district, and coordinates. Parking citations are an XLS-only legacy file and HPD crime stats are HTML links with no dataset, so neither was pulled |
| Weather (Open-Meteo) | JSON API, no key | Archive endpoint, daily, downtown Houston, Sep 1 to Dec 19, 2025 | 110 days of temperature and precipitation |
| USGS gauges | RDB text download | NWIS site service, Harris County stream gauges | 62 active gauges. FEMA floodplain service was unreachable; Harris County flood gauges not attempted |
| Calendar (Nager.Date) | JSON API, no key | US public holidays 2025 to 2027 | 51 federal holidays; Texas and city holidays not included |
| HCAD parcels | ArcGIS catalog search | Searched arcgis.com for HCAD parcel services | 10 candidate services found, none pulled. Parcel data is still untested |

Three ratings change on this evidence. Harris County's lookup moves
toward hard because of reCAPTCHA. The TDLR registry stays easy to
pull but feeds less than hoped, since storage facilities and
addresses are mostly absent. GovTow stays medium, with a condition:
a scheduled pull works, but only if you repeat the passes and union
on distinct Towing_Ids. One pass over the pages is not enough.


## Second pass, same day

Later on Dec 20, 2026 I prototyped the skipped sources that were
free to pull, then created the two accounts worth having. The catalog moved from 13 pulled, 4 partial, 30 skipped to
21 pulled, 8 partial, 18 skipped. Sanitised pullers for the new
sources are in [`prototype/`](../prototype/). Outputs stay local.

What changed:

- The TDLR tow and storage inquiry pulls over plain GET pagination.
  It is the lot registry the Socrata dataset lacked: 97 Houston
  storage facilities and 408 tow truck companies, addresses on every
  detail. GovTow lots match 34 of 37 exact, wreckers 130 of 160
  loose. Filed fee schedules are empty boilerplate.
- Texas Comptroller entity data is in Socrata dataset
  `9cir-efmm`, with a keyed public-data API as well. Searching every GovTow
  name and unioning with TDLR covers 152 of 160 wrecker names exact.
  DBA fields are near empty, and entity status has to be part of
  the match rule.
- Auction lists, rate caps, HPD NIBRS aggregates, TranStar RSS,
  NHTSA recalls and complaints, LEHD jobs, TxDOT traffic counts,
  and a Wayback snapshot inventory all pulled. HCAD parcels, FEMA
  floodplain, EPA fuel economy, and parking citation files did not.
- I created a Geocodio account on the free tier. All 742 deduped
  prototype addresses matched, lots 34 of 37 rooftop. Accuracy and
  state checks belong in the pipeline, because typos and freeway
  descriptions produce place-level and out-of-state matches.
- I created a TxDOT CRIS account and submitted a Houston 2026 test
  extract. The public Query Builder also works without an account.
  Details and limits are in [v1-sources.md](v1-sources.md).

The 18 still skipped are restricted, or need money, a contract, a
records request, or a human. The tables above list them with
reasons.

## Sources

Checked Dec 20, 2026. Harris County Sheriff towing page and the
FindMyTowedCar.org launch notice; GovTow and UR International product
material; Texas Public Information Act cost rules; TDLR licence data
on Texas Open Data and TDLR consumer towing information; City of
Houston GIS and open data; Census Geocoder, TIGERweb, and ACS;
OpenStreetMap Nominatim usage policy; Geocodio, Mapbox, and Google
geocoding pricing; NHTSA vPIC; NICB VINCheck; NMVTIS provider
pricing; TxDMV record access rules; NOAA NCEI, Iowa Environmental
Mesonet, and Open-Meteo; Houston TranStar data feeds; TxDOT CRIS;
HPD monthly crime data; Houston 311 and parking citations; Texas
Comptroller and Secretary of State entity data; Google Places and
Yelp pricing.

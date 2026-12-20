#!/usr/bin/env python3
"""Quick-and-dirty OpenTow data-source prototype.

Pulls every free, no-key source from docs/data-sources.md that can be
pulled in one sitting, Houston/Harris-scoped and capped, into DuckDB.
Everything else lands in the `catalog` table with the reason it was
skipped. Raw responses are kept in raw/, one CSV per table in csv/.

Outputs stay local: govtow_tows contains plates/VINs as published by
the source. raw/, csv/, and the DuckDB file are gitignored; never
commit them. Set CENSUS_API_KEY in the environment for the direct ACS
pull; without it that table is skipped and Census Reporter is the
fallback.
"""
import csv
import json
import re
import time
from datetime import date
from pathlib import Path

import duckdb
import requests

ROOT = Path(__file__).parent
RAW = ROOT / "raw"
CSV_DIR = ROOT / "csv"
RAW.mkdir(exist_ok=True)
CSV_DIR.mkdir(exist_ok=True)
DOC = ROOT.parent / "docs/data-sources.md"

S = requests.Session()
S.headers["User-Agent"] = "opentow-prototype/0.1 (local research, one-off pull)"
TODAY = date.today()

results = {}  # table -> (status, rows, note)


def save_raw(name, payload):
    (RAW / f"{name}.json").write_text(json.dumps(payload, indent=1, default=str))


def get(url, **kw):
    kw.setdefault("timeout", 60)
    for attempt in range(3):
        try:
            r = S.get(url, **kw)
            r.raise_for_status()
            return r
        except Exception:
            if attempt == 2:
                raise
            time.sleep(2 * (attempt + 1))


def arcgis_rows(url, params):
    """ArcGIS REST query -> list of attribute dicts (+geometry_json)."""
    p = {"where": "1=1", "outFields": "*", "f": "json", **params}
    d = get(url, params=p).json()
    if "error" in d:
        raise RuntimeError(d["error"])
    rows = []
    for f in d.get("features", []):
        row = dict(f.get("attributes") or f.get("properties") or {})
        if f.get("geometry"):
            row["geometry_json"] = json.dumps(f["geometry"])
        rows.append(row)
    return rows


def geojson_rows(url, params):
    p = {"where": "1=1", "outFields": "*", "f": "geojson", **params}
    d = get(url, params=p).json()
    rows = []
    for f in d.get("features", []):
        row = dict(f.get("properties") or {})
        row["geometry_json"] = json.dumps(f.get("geometry"))
        rows.append(row)
    return rows


TABLES = {}


def table(name, fn, note=""):
    try:
        rows = fn()
        TABLES[name] = rows
        save_raw(name, rows)
        results[name] = ("pulled", len(rows), note)
        print(f"OK   {name}: {len(rows)} rows")
        return rows
    except Exception as e:  # keep going; one dead source shouldn't kill the pull
        results[name] = ("failed", 0, f"{type(e).__name__}: {e}"[:300])
        print(f"FAIL {name}: {e}")
        return []


# ---------------------------------------------------------------- GovTow
GOVTOW = "https://api.govtow.com/HPDFMTC/"


def govtow_tows():
    # Ordering is unstable between requests, so one pass over the pages
    # dupes some tows and misses others (607 distinct of 769 on
    # 2026-12-20). Repeat passes and union; dedupe downstream.
    rows = []
    for _pass in range(3):
        rows += govtow_pass()
        distinct = len({r["Towing_Id"] for r in rows})
        print(f"  govtow pass {_pass + 1}: {len(rows)} rows, {distinct} distinct")
    return rows


def govtow_pass():
    rows, page = [], 1
    while True:
        params = dict(
            vehPlateNum="", vehVinNum="", stateId="", iP_Address="",
            towedFrom="", year="", makeId="", modelId="", towedFrmDate="",
            towedToDate=TODAY.strftime("%m/%d/%Y"), pageNum=page, pageSize=20,  # site default; 100 overlaps pages (unstable ordering)
        )
        batch = get(GOVTOW + "Vehicle/GetVehicleSearch", params=params).json()
        if not batch:
            break
        rows += batch
        total = int(batch[0].get("recordcount") or 0)
        print(f"  govtow page {page}: {len(rows)}/{total}")
        if len(rows) >= total:
            break
        page += 1
        time.sleep(0.3)
    return rows


tows = table("govtow_tows", govtow_tows, "advanced search, towedToDate=today, 3 passes (unstable ordering; see govtow_tows_deduped)")
table("govtow_makes", lambda: get(GOVTOW + "Complaint/GetMake").json())
table("govtow_years", lambda: get(GOVTOW + "Complaint/GetYear").json())
table("govtow_complaint_types", lambda: get(GOVTOW + "Complaint/GetComplainType").json())


def govtow_rates():
    rows, errors = [], 0
    for t in tows[:10]:
        try:
            d = get(GOVTOW + "Vehicle/GetRates", params={"TowingId": t["Towing_Id"]}).json()
            for r in d if isinstance(d, list) else [d]:
                rows.append({"Towing_Id": t["Towing_Id"], **r})
        except Exception:
            errors += 1
        time.sleep(0.3)
    if not rows:
        raise RuntimeError(f"GetRates 500 for all {errors} sampled Towing_Ids")
    return rows


table("govtow_rates_sample", govtow_rates, "GetRates for first 10 tows")

# ---------------------------------------------------------------- TDLR
def tdlr():
    rows, offset = [], 0
    where = ("upper(business_county)='HARRIS' and "
             "(upper(license_type) like '%TOW%' or upper(license_type) like '%STORAGE%')")
    while True:
        batch = get("https://data.texas.gov/resource/7358-krk7.json",
                    params={"$where": where, "$limit": 5000, "$offset": offset,
                            "$order": "license_number"}).json()
        rows += batch
        if len(batch) < 5000:
            return rows
        offset += 5000


tdlr_rows = table("tdlr_licenses_harris", tdlr,
                  "Socrata 7358-krk7; note: no VSF/storage-facility license type exists in it")

# ---------------------------------------------------------------- geography
table("houston_super_neighborhoods", lambda: geojson_rows(
    "https://services.arcgis.com/NummVBqZSIJKUeVR/arcgis/rest/services/"
    "COH_Super_Neighborhoods_view/FeatureServer/3/query",
    {"resultRecordCount": 200}))
table("hgac_superneighborhood_acs", lambda: arcgis_rows(
    "https://gis.h-gac.com/arcgis/rest/services/Census_ACS/COH_SuperNeighborhoods/MapServer/0/query",
    {"resultRecordCount": 200, "returnGeometry": "false"}),
    "ACS 2023 by super neighborhood, via H-GAC")
table("census_tiger_tracts_harris", lambda: arcgis_rows(
    "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/tigerWMS_Current/MapServer/8/query",
    {"where": "STATE='48' AND COUNTY='201'", "resultRecordCount": 2000,
     "returnGeometry": "false"}), "attributes only, no geometry")


def census_reporter():
    d = get("https://api.censusreporter.org/1.0/data/show/latest",
            params={"table_ids": "B01001", "geo_ids": "140|05000US48201"}).json()
    rows = []
    for geoid, vals in d["data"].items():
        est = vals["B01001"]["estimate"]
        rows.append({"geoid": geoid, "name": d["geography"][geoid]["name"],
                     "population": est.get("B01001001")})
    return rows


table("acs_tract_population_harris", census_reporter,
      "ACS via Census Reporter (api.census.gov now requires a key)")



def census_acs_direct():
    """ACS 5-year direct from api.census.gov. Needs CENSUS_API_KEY in
    the environment (free from Census; activation can take minutes to
    propagate). Raises without one, so the Census Reporter table
    stays the keyless fallback."""
    import os
    key = os.environ.get("CENSUS_API_KEY")
    if not key:
        raise RuntimeError("CENSUS_API_KEY not set")
    variables = "NAME,B01001_001E,B11001_001E,B19013_001E,B08201_001E,B25001_001E"
    rows = []
    for year in (2024, 2023):
        try:
            for level, params in [
                ("tract", {"for": "tract:*", "in": "state:48 county:201"}),
                ("place", {"for": "place:35000", "in": "state:48"}),
                ("county", {"for": "county:201", "in": "state:48"}),
            ]:
                d = get(f"https://api.census.gov/data/{year}/acs/acs5",
                        params={"get": variables, "key": key, **params}).json()
                header = d[0]
                for r in d[1:]:
                    rows.append({"acs_year": year, "geo_level": level,
                                 **dict(zip(header, r))})
            return rows
        except Exception:
            if year == 2023:
                raise
            rows = []
    return rows


table("acs_direct", census_acs_direct,
      "ACS 5yr direct (needs CENSUS_API_KEY): population, households, "
      "households by vehicles total, housing units; tract/place/county")
# ---------------------------------------------------------------- city context
def houston_311():
    url = ("https://mycity2.houstontx.gov/gisweb01/rest/services/311/"
           "HOUSTON311_RECENT_SR_SNOW/FeatureServer/0/query")
    try:
        return arcgis_rows(url, {"resultRecordCount": 1000, "returnGeometry": "false",
                                 "orderByFields": "CREATED_ON DESC"})
    except Exception:
        return arcgis_rows(url, {"resultRecordCount": 1000, "returnGeometry": "false"})


table("houston_311_sample", houston_311, "latest 1000, moving subset layer")

# ---------------------------------------------------------------- vehicle
table("nhtsa_makes", lambda: get(
    "https://vpic.nhtsa.dot.gov/api/vehicles/GetAllMakes",
    params={"format": "json"}).json()["Results"])

# ---------------------------------------------------------------- context
def weather():
    d = get("https://archive-api.open-meteo.com/v1/archive", params={
        "latitude": 29.7604, "longitude": -95.3698,
        "start_date": "2025-09-01", "end_date": "2025-12-19",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,rain_sum",
        "timezone": "America/Chicago"}).json()
    daily = d["daily"]
    return [dict(zip(daily.keys(), vals)) for vals in zip(*daily.values())]


table("weather_houston_daily", weather, "Open-Meteo archive, downtown Houston")


def usgs():
    text = get("https://waterservices.usgs.gov/nwis/site/",
               params={"format": "rdb", "countyCd": "48201",
                       "siteType": "ST", "siteStatus": "active"}).text
    lines = [l for l in text.splitlines() if l and not l.startswith("#")]
    header, rows = lines[0].split("\t"), []
    for l in lines[2:]:  # line 2 is the rdb format row
        rows.append(dict(zip(header, l.split("\t"))))
    return rows


table("usgs_stream_gauges_harris", usgs)


def holidays():
    rows = []
    for y in (2025, 2026, 2027):
        rows += get(f"https://date.nager.at/api/v3/PublicHolidays/{y}/US").json()
    return rows


table("us_holidays", holidays, "Nager.Date; TX/state holidays not included")

# ---------------------------------------------------------------- OSM
def osm():
    q = ('[out:json][timeout:60];'
         'nwr["name"~"tow(ing)?([^a-z]|$)",i](29.5,-95.8,30.1,-95.0);out center 500;')
    for attempt in range(3):
        r = S.post("https://overpass-api.de/api/interpreter", data={"data": q},
                   timeout=90)
        if r.ok and r.text.startswith("{"):
            d = r.json()
            break
        time.sleep(5 * (attempt + 1))
    else:
        raise RuntimeError(f"Overpass HTTP {r.status_code}: {r.text[:120]}")
    rows = []
    for e in d["elements"]:
        c = e.get("center") or e
        tags = e.get("tags", {})
        rows.append({"osm_type": e["type"], "osm_id": e["id"],
                     "lat": c.get("lat"), "lon": c.get("lon"),
                     "name": tags.get("name"), "amenity": tags.get("amenity"),
                     "shop": tags.get("shop"), "tags_json": json.dumps(tags)})
    return rows


table("osm_tow_poi_houston", osm, "Overpass: name has tow/towing as a word, Houston bbox, cap 500")

# ---------------------------------------------------------------- geocoding samples
def sample_addresses(n=20):
    out = []
    for r in tdlr_rows:
        addr = (r.get("business_address_line1") or "").strip()
        cityzip = (r.get("business_city_state_zip") or "").strip()
        if addr and "HOUSTON" in cityzip.upper():
            out.append(f"{addr}, {cityzip}")
        if len(out) >= n:
            break
    return out


def census_geocoder():
    rows = []
    for addr in sample_addresses():
        d = get("https://geocoding.geo.census.gov/geocoder/geographies/onelineaddress",
                params={"address": addr, "benchmark": "Public_AR_Current",
                        "vintage": "Current_Current", "format": "json"}).json()
        m = d["result"]["addressMatches"]
        row = {"input_address": addr, "matched": bool(m)}
        if m:
            row["matched_address"] = m[0]["matchedAddress"]
            row["lon"] = m[0]["coordinates"]["x"]
            row["lat"] = m[0]["coordinates"]["y"]
            row["tract"] = m[0]["geographies"]["Census Tracts"][0]["GEOID"]
        rows.append(row)
    return rows


geocoded = table("census_geocoder_sample", census_geocoder,
                 "20 TDLR Houston business addresses")


def nominatim():
    rows = []
    for addr in sample_addresses(5):
        d = get("https://nominatim.openstreetmap.org/search",
                params={"q": addr, "format": "json", "limit": 1}).json()
        rows.append({"input_address": addr, "matched": bool(d),
                     **({"display_name": d[0]["display_name"], "lat": d[0]["lat"],
                         "lon": d[0]["lon"]} if d else {})})
        time.sleep(1.1)  # public instance: 1 req/s
    return rows


nominatim_rows = table("nominatim_sample", nominatim, "5 addresses, 1 req/s")


def osrm():
    rows = []
    downtown = (-95.3698, 29.7604)
    pts = [r for r in geocoded if r.get("matched")] or \
        [r for r in nominatim_rows if r.get("matched")]
    for g in pts[:5]:
        url = (f"https://router.project-osrm.org/route/v1/driving/"
               f"{g['lon']},{g['lat']};{downtown[0]},{downtown[1]}")
        d = get(url, params={"overview": "false"}).json()
        route = d["routes"][0]
        rows.append({"from_address": g["input_address"], "to": "downtown Houston",
                     "distance_m": route["distance"], "duration_s": route["duration"]})
        time.sleep(0.5)
    return rows


table("osrm_route_sample", osrm, "public OSRM demo server, lot -> downtown")

# ---------------------------------------------------------------- HCAD attempt
def hcad():
    d = get("https://www.arcgis.com/sharing/rest/search",
            params={"q": "HCAD parcels", "f": "json", "num": 10}).json()
    return [{"title": i["title"], "type": i["type"], "url": i.get("url"),
             "owner": i["owner"]} for i in d.get("results", [])]


table("hcad_arcgis_search", hcad, "discovery only; parcel pull not attempted")

# ---------------------------------------------------------------- catalog
# Every source row in data-sources.md, with what happened to it here.
STATUS = [
    ("FindMyTowedCar.com", "pulled", "govtow_tows (+ makes/years/rates sample)"),
    ("GovTow / UR International direct feed", "skipped", "contract only, no public API"),
    ("Complaints and tow hearings", "skipped", "PDFs / records requests; govtow_complaint_types pulled instead"),
    ("HPD Auto Dealers", "skipped", "no public bulk dataset; needs agreement"),
    ("Texas Public Information Act", "skipped", "records request, not a pull"),
    ("FindMyTowedCar.org", "skipped", "Blazor app behind reCAPTCHA; not scraped"),
    ("Other agencies", "skipped", "no common API, one-by-one"),
    ("Tow and Go", "skipped", "H-GAC dataset not public"),
    ("Wrecker companies and storage lots directly", "skipped", "per-operator negotiation"),
    ("Tow-management platforms", "skipped", "access belongs to operator/agency"),
    ("Motor clubs", "skipped", "commercial contract, restricted"),
    ("Auction lists", "skipped", "per-sale PDFs; not attempted in prototype"),
    ("Crowdsourced", "skipped", "nothing to pull; would be collected"),
    ("Scraping services", "skipped", "paid; direct pull worked instead"),
    ("Wayback", "skipped", "spot snapshots; not attempted"),
    ("TDLR licence registry", "pulled", "tdlr_licenses_harris"),
    ("TDLR tow and storage lookup", "skipped", "form search, no API"),
    ("rate ordinances", "skipped", "PDFs; enter by hand when rates change"),
    ("Texas Comptroller", "skipped", "no taxable-entity dataset found on data.texas.gov"),
    ("Secretary of State", "skipped", "$1/search, no API"),
    ("Google Places", "skipped", "paid + caching terms"),
    ("OpenStreetMap points", "pulled", "osm_tow_poi_houston (Overpass)"),
    ("Appraisal District", "partial", "hcad_arcgis_search discovery only"),
    ("City of Houston GIS", "pulled", "houston_super_neighborhoods"),
    ("Harris County GIS", "pulled", "hgac_superneighborhood_acs (H-GAC)"),
    ("Census TIGER", "pulled", "census_tiger_tracts_harris + acs_tract_population_harris"),
    ("Census Geocoder", "pulled", "census_geocoder_sample (20 addresses)"),
    ("Nominatim", "pulled", "nominatim_sample (5 addresses)"),
    ("Commercial geocoders", "skipped", "paid / storage terms"),
    ("Address validation", "skipped", "subscription"),
    ("Routing", "pulled", "osrm_route_sample (5 routes)"),
    ("NHTSA vPIC", "pulled", "nhtsa_makes"),
    ("GovTow site make list", "pulled", "govtow_makes"),
    ("Vehicles on the road", "skipped", "aggregates / quote-based"),
    ("NHTSA recalls", "skipped", "optional context; not attempted"),
    ("NICB", "skipped", "~5 lookups/day"),
    ("NMVTIS", "skipped", "per-VIN pricing"),
    ("Commercial VIN", "skipped", "per-call pricing"),
    ("TxDMV title", "skipped", "DPPA-restricted"),
    ("Weather", "pulled", "weather_houston_daily (Open-Meteo)"),
    ("Flood", "partial", "usgs_stream_gauges_harris; FEMA NFHL unreachable, Harris gauges not attempted"),
    ("TranStar", "skipped", "live feed by contacting TranStar"),
    ("TxDOT CRIS", "skipped", "registration + extract mechanics unchecked"),
    ("NIBRS", "skipped", "CKAN entry is HTML links only, no dataset file"),
    ("311 and parking citations", "partial", "houston_311_sample pulled; parking citations XLS-only legacy file, not parsed"),
    ("Calendar and events", "pulled", "us_holidays"),
    ("Denominators", "partial", "ACS population pulled; LEHD / TxDOT counts not attempted"),
]


def catalog():
    rows, section = [], ""
    for line in DOC.read_text().splitlines():
        if line.startswith("## "):
            section = line[3:].strip()
        m = re.match(r"\| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|", line)
        if m and m.group(1).strip() != "Source":
            source = m.group(1).strip()
            status, note = "skipped", "not attempted"
            for key, s, n in STATUS:
                if key.lower() in source.lower():
                    status, note = s, n
                    break
            rows.append({"section": section, "source": source,
                         "feeds": m.group(2).strip(), "cost": m.group(3).strip(),
                         "difficulty": m.group(4).strip(),
                         "prototype_status": status, "prototype_note": note})
    return rows


catalog_rows = table("catalog", catalog, "every data-sources.md row + prototype status")

# ---------------------------------------------------------------- load DuckDB
con = duckdb.connect(str(ROOT / "opentow.duckdb"))
for name, rows in TABLES.items():
    if not rows:
        continue
    path = RAW / f"{name}.json"
    con.execute(f"DROP TABLE IF EXISTS {name}")
    con.execute(
        f"CREATE TABLE {name} AS SELECT * FROM read_json_auto('{path}', "
        f"format='array', union_by_name=true)")
    con.execute(f"COPY {name} TO '{CSV_DIR / (name + '.csv')}' (HEADER, DELIMITER ',')")

if "govtow_tows" in TABLES:
    con.execute("DROP TABLE IF EXISTS govtow_tows_deduped")
    con.execute("CREATE TABLE govtow_tows_deduped AS SELECT DISTINCT * FROM govtow_tows")
    con.execute(f"COPY govtow_tows_deduped TO '{CSV_DIR / 'govtow_tows_deduped.csv'}' (HEADER, DELIMITER ',')")
con.execute("DROP TABLE IF EXISTS _pull_log")
con.execute("CREATE TABLE _pull_log (table_name VARCHAR, status VARCHAR, "
            "rows INTEGER, note VARCHAR, pulled_at TIMESTAMP)")
for name, (status, n, note) in results.items():
    con.execute("INSERT INTO _pull_log VALUES (?,?,?,?,now())", [name, status, n, note])
con.close()

print("\n== summary ==")
for name, (status, n, note) in results.items():
    print(f"{status:7} {name:38} {n:>7}  {note}")
print(f"\ncatalog: {len(catalog_rows)} sources, "
      f"{sum(r['prototype_status']=='pulled' for r in catalog_rows)} pulled, "
      f"{sum(r['prototype_status']=='partial' for r in catalog_rows)} partial, "
      f"{sum(r['prototype_status']=='skipped' for r in catalog_rows)} skipped")

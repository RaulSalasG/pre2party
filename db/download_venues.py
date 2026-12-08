import csv
from datetime import datetime, timezone
import hashlib
import io
import json
import math
from pathlib import Path
from urllib.parse import urlparse

import requests

DATA_DIR = Path(__file__).resolve().parent / "data"
ENDPOINTS = [
    "https://ovp.dresel.systems/api-na/interpreter",
    "https://overpass.private.coffee/api/interpreter",
]
QUERY = """
[out:json][timeout:40];
area["wikidata"="Q100"]["boundary"="administrative"]->.boston;
nwr["amenity"~"^(nightclub|bar|pub)$"](area.boston);
out center tags;
"""
COLUMNS = [
    "venue_id", "name", "category", "latitude", "longitude", "address",
    "website", "opening_hours", "music", "osm_url",
]


def clean_snapshot(raw_bytes, endpoint, downloaded_at, query=QUERY):
    data = json.loads(raw_bytes)
    if not isinstance(data, dict) or not isinstance(data.get("elements"), list):
        raise ValueError("The source did not return an Overpass JSON dataset.")
    if data.get("remark"):
        raise ValueError("The source reported a query error; the existing snapshot was kept.")
    rows = []
    seen = set()
    skipped = {"no_name": 0, "wrong_category": 0, "invalid_coordinates": 0,
               "duplicate_id": 0, "closed_or_disused": 0}
    counts = {"bar": 0, "pub": 0, "nightclub": 0}
    available = {"address": 0, "website": 0, "opening_hours": 0, "music": 0}
    centers_used = 0
    whitespace_cleaned = 0
    rejected_websites = 0
    for element in data["elements"]:
        tags = element.get("tags", {})
        original_name = tags.get("name", "")
        name = original_name.strip()
        if not name:
            skipped["no_name"] += 1
            continue
        category = tags.get("amenity", "")
        if category not in counts:
            skipped["wrong_category"] += 1
            continue
        if tags.get("disused") == "yes" or tags.get("abandoned") == "yes":
            skipped["closed_or_disused"] += 1
            continue
        center = element.get("center", {})
        latitude = element.get("lat", center.get("lat"))
        longitude = element.get("lon", center.get("lon"))
        try:
            latitude = float(latitude)
            longitude = float(longitude)
        except (TypeError, ValueError):
            skipped["invalid_coordinates"] += 1
            continue
        if not math.isfinite(latitude) or not math.isfinite(longitude):
            skipped["invalid_coordinates"] += 1
            continue
        if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
            skipped["invalid_coordinates"] += 1
            continue
        element_type = element.get("type")
        element_id = element.get("id")
        if element_type not in ["node", "way", "relation"] or not isinstance(element_id, int):
            raise ValueError("An OSM element has no valid type and ID.")
        venue_id = f"{element_type}:{element_id}"
        if venue_id in seen:
            skipped["duplicate_id"] += 1
            continue
        seen.add(venue_id)
        if "lat" not in element:
            centers_used += 1
        if name != original_name:
            whitespace_cleaned += 1
        address_parts = []
        for key in ["addr:housenumber", "addr:street", "addr:city", "addr:postcode"]:
            if tags.get(key):
                address_parts.append(tags[key])
        website = (tags.get("website") or tags.get("contact:website") or "").strip()
        parsed_url = urlparse(website)
        if website and (parsed_url.scheme not in ["http", "https"] or not parsed_url.netloc):
            website = ""
            rejected_websites += 1
        row = {
            "venue_id": venue_id,
            "name": name,
            "category": category,
            "latitude": latitude,
            "longitude": longitude,
            "address": " ".join(address_parts),
            "website": website,
            "opening_hours": tags.get("opening_hours", ""),
            "music": tags.get("music", ""),
            "osm_url": f"https://www.openstreetmap.org/{element_type}/{element_id}",
        }
        rows.append(row)
        counts[category] += 1
        for field in available:
            if row[field]:
                available[field] += 1
    if not rows:
        raise ValueError("No usable venues were downloaded; the existing snapshot was kept.")
    missing = {}
    for field in available:
        missing[field] = len(rows) - available[field]
    metadata = {
        "source": "OpenStreetMap contributors, via Overpass API",
        "source_url": endpoint,
        "query": query.strip(),
        "downloaded_at_utc": downloaded_at,
        "osm_timestamp_utc": data.get("osm3s", {}).get("timestamp_osm_base"),
        "copyright": data.get("osm3s", {}).get("copyright", "OpenStreetMap contributors"),
        "license": "Open Database License (ODbL) 1.0",
        "license_url": "https://www.openstreetmap.org/copyright",
        "raw_sha256": hashlib.sha256(raw_bytes).hexdigest(),
        "raw_bytes": len(raw_bytes),
        "raw_elements": len(data["elements"]),
        "cleaned_venues": len(rows),
        "skipped_rows": skipped,
        "category_counts": counts,
        "fields_available": available,
        "missing_fields_stored_as_null": missing,
        "transformations": {
            "coordinate_pairs_written_as_float": len(rows),
            "way_or_relation_centers_used": centers_used,
            "names_with_outer_whitespace_removed": whitespace_cleaned,
            "non_http_websites_removed": rejected_websites,
        },
        "limitations": [
            "OSM is community-maintained and does not confirm that a venue is currently operating.",
            "A geometry center is an approximate map point, not an entrance or route waypoint.",
            "Missing information stays empty; no ticket prices, ticket availability or music styles were invented.",
            "Website links come from OSM and are not verified ticket checkout links.",
        ],
    }
    return rows, metadata


def save_snapshot(raw_bytes, rows, metadata):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    csv_text = io.StringIO(newline="")
    writer = csv.DictWriter(csv_text, fieldnames=COLUMNS)
    writer.writeheader()
    writer.writerows(rows)
    files = [
        ("venues_raw.json", raw_bytes),
        ("venues.csv", csv_text.getvalue().encode("utf-8")),
        ("venues_metadata.json", (json.dumps(metadata, indent=2, ensure_ascii=False) + "\n").encode("utf-8")),
    ]
    for name, content in files:
        pending = DATA_DIR / (name + ".pending")
        pending.write_bytes(content)
    for name, content in files:
        (DATA_DIR / (name + ".pending")).replace(DATA_DIR / name)


def download():
    failures = []
    for endpoint in ENDPOINTS:
        try:
            reply = requests.get(
                endpoint,
                params={"data": QUERY},
                headers={"User-Agent": "Pre2Party/0.1 academic Boston nightlife prototype"},
                timeout=(10, 65),
            )
            reply.raise_for_status()
            downloaded_at = datetime.now(timezone.utc).isoformat()
            rows, metadata = clean_snapshot(reply.content, endpoint, downloaded_at)
            save_snapshot(reply.content, rows, metadata)
            print(f"Downloaded {metadata['raw_elements']} OSM records; kept {len(rows)} named venues.")
            print("Skipped rows:", metadata["skipped_rows"])
            print("Available fields:", metadata["fields_available"])
            print("Saved original JSON, cleaned CSV and provenance in db/data/.")
            return metadata
        except (requests.RequestException, ValueError) as error:
            failures.append(f"{endpoint}: {type(error).__name__}")
    raise RuntimeError("Download failed. Existing data files were not changed. " + "; ".join(failures))


if __name__ == "__main__":
    download()

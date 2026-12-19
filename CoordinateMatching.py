"""
Program takes query_names of places and returns spatial coordinates in a new
Excel sheet "places_geocoded.xlsx".

The geocoding library geopy sends the query_name values to a geocoding service
and return latitude and longitude.

A few practical caveats with Python for this specific list:
Most places geocode cleanly (like countries, major cities, counties, and well-known
London landmarks/areas). However, some specific/minor entries need manual lookup
(like very specific streets/addresses, local roads and minor/older names (Eeles Park,
London, UK, Boars Hill, Oxfordshire, UK)).

These will return no hit and need to be added manually.
"""

import json
from pathlib import Path
import time
from geopy.geocoders import Nominatim
import pandas as pd

import certifi
import ssl



#input_path = "literary_places_Woolf_Project.xlsx" #TODO Update name if necessary or delete hashtag
#sheet_name = "query_names" #TODO Update name if necessary or delete hashtag
#output_path = "places_geocoded.xlsx" #TODO delete hashtag when ready to run; ; be careful not to overwrite manually edited excel sheets
#cache_path = Path("geocode_cache.json") #TODO Update name if necessary or delete hashtag

df = pd.read_excel(input_path, sheet_name=sheet_name)

# Load existing cache if present
cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}


ctx = ssl.create_default_context(cafile=certifi.where())
geolocator = Nominatim(
    user_agent="voyage_out_places_script_v1",
    ssl_context=ctx,
    timeout=15,
)


lats, lons, matched_addresses = [], [], []

for q in df["query_name"]:
  # Skip blank or non-string entries
  if pd.isna(q) or not str(q).strip():
    lats.append(None)
    lons.append(None)
    matched_addresses.append(None)
    continue

  query = str(q).strip()

  if query not in cache:
    try:
      location = geolocator.geocode(query, timeout=10)
      if location:
        cache[query] = {
            "lat": location.latitude,
            "lon": location.longitude,
            "matched_address": location.address,
        }
      else:
        cache[query] = {
            "lat": None,
            "lon": None,
            "matched_address": None,
        }
    except Exception as e:
      cache[query] = {
          "lat": None,
          "lon": None,
          "matched_address": f"ERROR: {e}",
      }
    # Pause slightly over 1 or 2 seconds per public Nominatim guidelines:
    # If using a public service like OpenStreetMap Nominatim in Python,
    # include a descriptive User-Agent, sleep ~2 second between requests,
    # and save results to a CSV/JSON cache so you only query each unique place
    # once.
    time.sleep(2)
    cache_path.write_text(
        json.dumps(cache, indent=2, ensure_ascii=False), encoding="utf-8"
    )

  entry = cache[query]
  lats.append(entry["lat"])
  lons.append(entry["lon"])
  matched_addresses.append(entry["matched_address"])

df["lat"] = lats
df["lon"] = lons
df["matched_address"] = matched_addresses

df.to_excel(output_path, index=False)
print(f"Done. Saved results to {output_path}")
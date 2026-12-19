"""
This Python script combines two Excel spreadsheets of literary place mentions
and geocoded coordinates, groups repeated mentions of the same location in the
same novel into one record, and then exports the merged dataset as a GeoJSON file
(woolf_places2.geojson) for mapping.

Note that GeoJSON requires coordinates in the order [longitude, latitude].

Two Excel files need to be merged:
Table A (raw mentions): novel, place, quote
Table B (geocoded coordinates): novel, place, query_name, lat, lon, matched_address

"""
import json
import pandas as pd

# Merging the two tables:
# 1. Mentions with quotes
mentions = pd.read_excel(
    "literary_places_Woolf_Project.xlsx", sheet_name="CleanedQuotesPlaces"
)  # novel, place, cleaned_quote

# 2. Cleaned query names with geocoded coordinates
coords = pd.read_excel(
    "places_geocoded.xlsx"
)  # place, query_name, novel, lat, lon, matched_address

df = mentions.merge(coords, on=["novel", "place"], how="left")

# Keep only mappable rows with valid coordinates
df["lat"] = pd.to_numeric(df["lat"], errors="coerce")
df["lon"] = pd.to_numeric(df["lon"], errors="coerce")
df = df.dropna(subset=["query_name", "lat", "lon"])

df["cleaned_quote"] = df["cleaned_quote"].fillna("").astype(str).str.strip()
df["matched_address"] = df["matched_address"].fillna("").astype(str)


def join_quotes(series):
  # Deduplicate while preserving order, ignoring empty strings
  unique_quotes = list(dict.fromkeys(q for q in series if q))
  return "\n\n---\n\n".join(unique_quotes)


#Collapses all rows sharing the same [novel, place, query_name] triple into a single row.
grouped = df.groupby(["novel", "place", "query_name"], as_index=False).agg(
    lat=("lat", "first"),
    lon=("lon", "first"),
    matched_address=("matched_address", "first"),
    context=("cleaned_quote", join_quotes),
    quote_count=("cleaned_quote", lambda s: sum(1 for q in dict.fromkeys(x for x in s if x))),
)

features = []
for _, row in grouped.iterrows():
  features.append({
      "type": "Feature",
      "geometry": {
          "type": "Point",
          "coordinates": [float(row["lon"]), float(row["lat"])],
      },
      "properties": {
          "novel": str(row["novel"]),
          "place": str(row["place"]),
          "query_name": str(row["query_name"]),
          "matched_address": str(row["matched_address"]),
          "quote_count": int(row["quote_count"]),
          "context": str(row["context"]),
      },
  })

with open("woolf_places2.geojson", "w", encoding="utf-8") as f:
  json.dump({"type": "FeatureCollection", "features": features}, f, indent=2)
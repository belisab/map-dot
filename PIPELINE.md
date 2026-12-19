# Project Pipeline

## Documentation

### 1. Extraction of spaces, post-OCR correction, and manual work

In the script `SpaceExtraction2.py`, mentions of geographical place names were extracted from the novels' text files through a 
Named Entity Recognition (NER) analysis that spotted geopolitical entities (GPE) and facilities (FAC). 
These include words from categories like countries, cities, streets, buildings, monuments, etc.
Context quotes around the place names were also saved.

The quotes and place names had to be corrected from OCR errors which mainly had to do with
missing spaces between characters. Gemini was prompted to fix OCR errors.

In addition, the NER analysis required hand correction to detect false positives. The NER analysis also detected
words that morphologically are similar to real-world place names.

* Deleted false positives like 
  * [brancheshad] and [notthinking]. 
  * character names like [Willoughby] and [St. John]. 
* Corrected  slight errors like [inNew Zealand] --> changed to [New Zealand] in both place and quote columns.
* For recurring errors that had been caused by the process of NLP tokenisation and detokenisation (splitting text and gluing it back together), I used Excel regex filters to correct the errors.
    


### 2. Manual reviews: from places to data queries
Next, I copied the place list into a new Excel sheet in the same file `literary_places_woolf_project.xlsx` with an additional column "query_name"
While the list of "places" was clean, the places were not listed in a format for which coordinates could have been automatically fetched. 
Each unique place had to be transformed to "query_name". The process included:
* Disambiguation of places with more than one location around the world and deleting place mentions for historical places that do not exist anymore. For this purpose, I prompted Gemini to return a clean list with place names that can be used to get coordinates. I manually checked all of them.
* For fictional places, I found real-world places that resemble the fictional places according to scholars. This was a deliberate design choice.
* Removed duplicates.


### 3. Fetching Coordinates
Using the clean query_name list, the script in `CoordinateMatching.py` fetched corresponding 
coordinates for each place and stored them in an Excel file. 
I manually  added some coordinates and matched addresses where those were missing.


### 4. Compiling all metadata into a GeoJSON file for mapping
In order to get the coordinates and quotes to display on a map, I needed to 
combine all metadata into a GeoJSON file that could later be used for a map.

The script `GeoJSONMatching.py` combines two Excel spreadsheets of literary place mentions
and geocoded coordinates, groups repeated mentions of the same location in the
same novel into one record, and then exports the merged dataset as a GeoJSON file
(`woolf_places2.geojson`) for mapping.


### 5. Finally, mapping!
After all metadata is compiled, `index.html` 
uses MapLibre GL JS and OpenFreeMap as the map base and 
displays all data as clickable dots on a map with an option to filter and 
search for quotes by place.  

### Things to improve in the next iteration
Technicalities
* Run automated OCR correction before NER. 
* Need to fix `SpaceExtraction2.py` so all tokens are kept in 
the quote. 

Design
* This pilot project did not have a specific end user in mind, so the interface
should in future iterations be designed with more specific needs in mind. 

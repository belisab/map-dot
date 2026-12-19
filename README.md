# The Woolf Web Map Project
## Description

This repository contains code for a pilot project that enables a user to navigate
Virginia Woolf's _Mrs Dalloway_ and _The Voyage Out_ spatially through a map. 

Click to open the [Woolf Web Map](https://belisab.github.io/map-dot/)
 
## Preliminaries

To reproduce the results, do the following:
1. First download .txt files of Virginia Woolf's _Mrs Dalloway_ and _The Yoyage Out_. Add them to the same project folder.
2. Install the libraries defined in requirements.txt using the following command: `pip install -r requirements.txt`
3. Install `python -m spacy download en_core_web_lg`
4. See [PIPELINE.md](PIPELINE.md) for manual steps required in the process like disambiguation of places, NER correction, post-OCR correction, and caveats.

## Codebase
`SpaceExtraction2.py` tokenises the text sources, extracts places and the context in which place names are mentioned. 
https://belisab.github.io/map-dot/
`CoordinateMatching.py` fetches coordinates for the mentioned places.

`GeoJSONMatching.py` combines all metadata (novel title, place mention, place query, coordinates, quote context) into one JSON file for mapping.

`index.html` uses MapLibre GL JS and OpenFreeMap as its base and creates an interactive webpage for navigating Woolf's mentioned places spatially.




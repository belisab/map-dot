"""
This script extracts mentions of place names from two novels' text files through a
Named Entity Recognition (NER) analysis. NER categories include geopolitical entities (GPE) and facilities (FAC).
Context quotes around the place names are saved alongside the place mention in an Excel sheet.

NOTE: OCR errors and incorrect place detection
    The quotes and place names need cleansing of OCR errors which mainly has to do with
missing spaces between characters. Gemini was prompted to fix OCR errors and manual
edits ensured quality.
    In addition, the NER analysis needed correction by hand since NER detected both
actual places and words that are similar to place names. That is how NER also found
Woolf's imagined/fictive places for which I added a corresponding real-word "query place".
"""
import re
import pandas as pd
import spacy

TARGET_LABELS = {"GPE", "FAC"}
WINDOW_SIZE = 10


def get_text(filename, beginning, end):
    """
    Cuts pre- and post-text not belonging to the story and removes line breaks
    as well as trailing hyphens.
    """
    with open(filename, encoding="utf-8") as file:
        text_as_string = file.read()

    index_of_beginning = text_as_string.find(beginning)
    start_idx = index_of_beginning if index_of_beginning != -1 else 0

    index_of_end = text_as_string.find(end, start_idx)
    story_text = (
        text_as_string[start_idx:index_of_end]
        if index_of_end != -1
        else text_as_string[start_idx:]
    )

    text = ""
    lines = story_text.splitlines()
    for line in lines:
        if line.endswith("- "):
            x = line.rstrip("- ")
        else:
            x = line.replace("\n", " ")
        text += x
    return text


def tokenize_with_spans(text):
    """Return word tokens with (start_char, end_char) offsets in text."""
    return [(m.group(0), m.start(), m.end()) for m in re.finditer(r"\S+", text)]


def extract_context_quote(text, words, ent_start, ent_end, window=WINDOW_SIZE):
    """Return a quote with up to `window` words before/after and [marked] entity."""
    before_words = []
    after_words = []

    for word, w_start, w_end in words:
        if w_end <= ent_start:
            before_words.append(word)
        elif w_start >= ent_end:
            after_words.append(word)

    left_slice = before_words[-window:]
    right_slice = after_words[:window]
    marked_entity = f"[{text[ent_start:ent_end]}]"

    parts = []
    if left_slice:
        parts.append(" ".join(left_slice))
    parts.append(marked_entity)
    if right_slice:
        parts.append(" ".join(right_slice))

    quote = " ".join(parts)
    if len(before_words) > window:
        quote = "... " + quote
    if len(after_words) > window:
        quote = quote + " ..."
    return quote


def extract_novel_mentions(novel_title, text, words, doc):
    """Extract GPE and FAC mentions with surrounding context quotes."""
    records = []
    for ent in doc.ents:
        if ent.label_ in TARGET_LABELS:
            quote = extract_context_quote(
                text=text,
                words=words,
                ent_start=ent.start_char,
                ent_end=ent.end_char,
                window=WINDOW_SIZE,
            )
            records.append(
                {
                    "novel": novel_title,
                    "place": ent.text.strip(),
                    "quote": quote,
                }
            )
    return records


def main():
    nlp = spacy.load("en_core_web_lg")
    nlp.max_length = 2_500_000

    novels = [
        (
            "The Voyage Out",
            "TheVoyageOut.txt.utf-8",
            "CHAPTER I",
            "*** END OF THE PROJECT GUTENBERG EBOOK",
        ),
        (
            "Mrs Dalloway",
            "MrsDalloway.txt.utf-8",
            "Mrs. Dalloway said she would buy the flowers herself.",
            "THE END",
        ),
        (
            "Jacob's Room",
            "JacobsRoom.txt.utf-8",
            "CHAPTER ONE",
            "*** END OF THE PROJECT GUTENBERG EBOOK",
        ),
    ]

    all_rows = []
    for title, filename, beginning, end in novels:
        text = get_text(filename, beginning, end)
        words = tokenize_with_spans(text)
        doc = nlp(text)
        novel_rows = extract_novel_mentions(title, text, words, doc)
        print(f"{title}: extracted {len(novel_rows)} GPE/FAC mentions")
        all_rows.extend(novel_rows)

    df = pd.DataFrame(all_rows, columns=["novel", "place", "quote"])
    output_path = "NEW_literary_places_Woolf_Project.xlsx" #TODO check if you want to overwrite old file or create NEW
    df.to_excel(output_path, index=False, engine="openpyxl")
    print(f"Saved {len(df)} total rows to {output_path}")


if __name__ == "__main__":
    main()
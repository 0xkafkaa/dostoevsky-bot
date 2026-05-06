import os
import re

INPUT_DIR  = "corpus"
OUTPUT_DIR = "cleaned"

# Gutenberg boilerplate markers
HEADER_MARKERS = [
    "*** START OF THE PROJECT GUTENBERG",
    "*** START OF THIS PROJECT GUTENBERG",
    "*END*THE SMALL PRINT",
    "END OF THE PROJECT GUTENBERG",
]
FOOTER_MARKERS = [
    "*** END OF THE PROJECT GUTENBERG",
    "*** END OF THIS PROJECT GUTENBERG",
    "End of the Project Gutenberg",
    "End of Project Gutenberg",
]

def strip_gutenberg_wrapper(text):
    """Remove everything before the start marker and after the end marker."""
    start_idx = 0
    for marker in HEADER_MARKERS:
        idx = text.find(marker)
        if idx != -1:
            # Move past this line
            start_idx = text.find("\n", idx) + 1
            break

    end_idx = len(text)
    for marker in FOOTER_MARKERS:
        idx = text.find(marker)
        if idx != -1:
            end_idx = idx
            break

    return text[start_idx:end_idx]

def remove_chapter_headings(text):
    """Remove lines that are purely structural headings."""
    patterns = [
        r"^\s*CHAPTER\s+[IVXLCDM\d]+\.?\s*$",
        r"^\s*PART\s+[IVXLCDM\d]+\.?\s*$",
        r"^\s*BOOK\s+[IVXLCDM\d]+\.?\s*$",
        r"^\s*PROLOGUE\s*$",
        r"^\s*EPILOGUE\s*$",
        r"^\s*[IVXLCDM]+\.\s*$",          # standalone Roman numerals
        r"^\s*\d+\.\s*$",                  # standalone Arabic numerals
    ]
    combined = re.compile("|".join(patterns), re.IGNORECASE | re.MULTILINE)
    return combined.sub("", text)

def remove_translator_notes(text):
    """Remove common translator footnote patterns."""
    # Lines starting with * or † typically footnotes
    text = re.sub(r"^\s*[\*†‡]\s*.+$", "", text, flags=re.MULTILINE)
    # [Footnote: ...] blocks
    text = re.sub(r"\[Footnote[^\]]*\]", "", text, flags=re.IGNORECASE)
    # [Transcriber's note: ...] blocks
    text = re.sub(r"\[Transcriber[^\]]*\]", "", text, flags=re.IGNORECASE)
    return text

def fix_encoding_artifacts(text):
    """Fix common Gutenberg encoding quirks."""
    replacements = {
        "\x92": "'",   # Windows curly apostrophe
        "\x93": '"',   # Windows left quote
        "\x94": '"',   # Windows right quote
        "\x96": "—",   # en dash
        "\x97": "—",   # em dash
        "_": "",        # underscores used for italics in plain text
    }
    for bad, good in replacements.items():
        text = text.replace(bad, good)
    return text

def normalize_whitespace(text):
    """Collapse excess blank lines, strip trailing spaces."""
    # Remove trailing spaces on each line
    text = re.sub(r"[ \t]+$", "", text, flags=re.MULTILINE)
    # Collapse 3+ blank lines into exactly 2 (one paragraph break)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()

def clean_file(filename):
    input_path  = os.path.join(INPUT_DIR, filename)
    output_path = os.path.join(OUTPUT_DIR, filename)

    with open(input_path, "r", encoding="utf-8", errors="replace") as f:
        text = f.read()

    original_len = len(text)

    text = strip_gutenberg_wrapper(text)
    text = remove_chapter_headings(text)
    text = remove_translator_notes(text)
    text = fix_encoding_artifacts(text)
    text = normalize_whitespace(text)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(text)

    removed_pct = round((1 - len(text) / original_len) * 100)
    print(f"  {filename:45s}  {len(text):>10,} chars  (-{removed_pct}% noise)")

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print(f"Cleaning files from ./{INPUT_DIR}/ → ./{OUTPUT_DIR}/\n")

    txt_files = [f for f in sorted(os.listdir(INPUT_DIR)) if f.endswith(".txt")]
    if not txt_files:
        print("No .txt files found in corpus/. Run download_corpus.py first.")
        return

    for filename in txt_files:
        clean_file(filename)

    print(f"\nAll done. Cleaned files are in ./{OUTPUT_DIR}/")
    print("\nQuick sanity check — first 300 chars of cleaned Crime and Punishment:")
    sample_path = os.path.join(OUTPUT_DIR, "crime_and_punishment.txt")
    if os.path.exists(sample_path):
        with open(sample_path) as f:
            print("\n" + f.read(300) + "...\n")

if __name__ == "__main__":
    main()

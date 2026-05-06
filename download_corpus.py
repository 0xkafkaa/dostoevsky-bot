import requests
import time
import os

# Project Gutenberg plain text URLs
BOOKS = {
    "crime_and_punishment": {
        "title": "Crime and Punishment",
        "url": "https://www.gutenberg.org/cache/epub/2554/pg2554.txt"
    },
    "brothers_karamazov": {
        "title": "The Brothers Karamazov",
        "url": "https://www.gutenberg.org/cache/epub/28054/pg28054.txt"
    },
    "the_idiot": {
        "title": "The Idiot",
        "url": "https://www.gutenberg.org/cache/epub/2638/pg2638.txt"
    },
    "notes_from_underground": {
        "title": "Notes from Underground",
        "url": "https://www.gutenberg.org/cache/epub/600/pg600.txt"
    },
    "demons": {
        "title": "Demons (The Possessed)",
        "url": "https://www.gutenberg.org/cache/epub/8117/pg8117.txt"
    },
}

OUTPUT_DIR = "corpus"

def download_book(name, info):
    print(f"Downloading: {info['title']}...")
    try:
        headers = {"User-Agent": "Mozilla/5.0 (educational research)"}
        response = requests.get(info["url"], headers=headers, timeout=30)
        response.raise_for_status()

        # Gutenberg files are UTF-8 but sometimes have BOM — strip it
        text = response.content.decode("utf-8-sig")

        filepath = os.path.join(OUTPUT_DIR, f"{name}.txt")
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(text)

        size_kb = len(text) // 1024
        print(f"  Saved {filepath}  ({size_kb} KB, {len(text):,} chars)")
        return True

    except requests.exceptions.RequestException as e:
        print(f"  ERROR: {e}")
        return False

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print(f"Saving to ./{OUTPUT_DIR}/\n")

    success, failed = [], []

    for name, info in BOOKS.items():
        ok = download_book(name, info)
        (success if ok else failed).append(info["title"])
        time.sleep(2)  # be polite to Gutenberg's servers

    print(f"\nDone.")
    print(f"  Downloaded : {len(success)} books")
    if failed:
        print(f"  Failed     : {', '.join(failed)}")

    print("\nFiles in corpus/:")
    for f in sorted(os.listdir(OUTPUT_DIR)):
        path = os.path.join(OUTPUT_DIR, f)
        print(f"  {f:40s}  {os.path.getsize(path) // 1024} KB")

if __name__ == "__main__":
    main()

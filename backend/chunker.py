import re
# -----------------------------------------------
# CONFIG
# -----------------------------------------------
CHUNK_SIZE = 500        # characters per chunk
CHUNK_OVERLAP = 50      # overlap between chunks

def clean_text(text):
    """Remove garbage characters and normalize whitespace"""

    # Fix common encoding garbage
    text = text.replace("Â¶", "")
    text = text.replace("Â", "")
    text = text.replace("\xa0", " ")    # non-breaking space
    text = text.replace("\u00b6", "")   # paragraph symbol
    text = text.replace('â€"', "—")
    text = text.replace("â€™", "'")
    text = text.replace("â€œ", '"')
    text = text.replace("â€", '"')

    # Collapse multiple spaces/newlines into one
    text = re.sub(r'\s+', ' ', text)

    # Strip leading/trailing whitespace
    text = text.strip()

    return text

def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    """Split a long text into overlapping chunks"""
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]

        if chunk.strip():  # skip empty chunks
            chunks.append(chunk)

        # Move forward but keep some overlap
        start += chunk_size - overlap

    return chunks

def process_scraped_data(scraped_data):
    """
    Takes the output from scraper.py
    Returns a list of chunks with their source URL attached
    """
    all_chunks = []

    for page in scraped_data:
        url = page["url"]
        raw_text = page["content"]

        # Step 1: Clean
        cleaned = clean_text(raw_text)

        # Step 2: Skip pages with barely any content
        if len(cleaned) < 100:
            print(f"Skipping (too short): {url}")
            continue

        # Step 3: Chunk
        chunks = chunk_text(cleaned)

        # Step 4: Attach metadata to each chunk
        for i, chunk in enumerate(chunks):
            all_chunks.append({
                "url": url,
                "chunk_index": i,
                "content": chunk
            })

        print(f"✅ {url} → {len(chunks)} chunks")

    print(f"\n📦 Total chunks created: {len(all_chunks)}")
    return all_chunks

# Test it
if __name__ == "__main__":
    # Import and run scraper to get live data
    from scraper import scrape_website

    print("=== SCRAPING ===")
    scraped = scrape_website()

    print("\n=== CHUNKING ===")
    chunks = process_scraped_data(scraped)

    # Preview first 3 chunks
    print("\n--- Preview of first 3 chunks ---")
    for chunk in chunks[:3]:
        print(f"\nURL: {chunk['url']}")
        print(f"Chunk #{chunk['chunk_index']}")
        print(f"Content: {chunk['content'][:300]}")
        print("-" * 40)
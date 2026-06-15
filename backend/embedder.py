import os
import psycopg2
from dotenv import load_dotenv
from google import genai
from google.genai import types
from db import get_connection
from scraper import scrape_website
from chunker import process_scraped_data
import time

load_dotenv()

# -----------------------------------------------
# CONFIG
# -----------------------------------------------
EMBEDDING_MODEL = "models/gemini-embedding-001"
client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))


def get_embedding(text):
    """Convert a text chunk into a vector using Google's embedding model"""
    result = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=text,
        config=types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT")
    )
    return result.embeddings[0].values  # returns a list of floats


def store_chunks(chunks):
    """Store all chunks with their embeddings into PostgreSQL"""
    conn = get_connection()
    cur = conn.cursor()

    # Clear old data so we don't duplicate on re-runs
    cur.execute("DELETE FROM chunks;")
    print("🗑️  Cleared old chunks from DB\n")

    for i, chunk in enumerate(chunks):
        print(f"Embedding chunk {i+1}/{len(chunks)}: {chunk['url'][:60]}...")

        # Rate limiting — free tier allows 100 requests/minute
        # 0.7s delay = ~85 requests/minute, safely under the limit
        time.sleep(0.7)

        # Step 1: Get embedding for this chunk
        embedding = get_embedding(chunk["content"])

        # Step 2: Insert into DB
        cur.execute(
            """
            INSERT INTO chunks (url, chunk_index, content, embedding)
            VALUES (%s, %s, %s, %s)
            """,
            (
                chunk["url"],
                chunk["chunk_index"],
                chunk["content"],
                embedding
            )
        )

    conn.commit()
    cur.close()
    conn.close()

    print(f"\n✅ Stored {len(chunks)} chunks with embeddings in PostgreSQL!")


if __name__ == "__main__":
    print("=== SCRAPING ===")
    scraped = scrape_website()

    print("\n=== CHUNKING ===")
    chunks = process_scraped_data(scraped)

    print("\n=== EMBEDDING + STORING ===")
    store_chunks(chunks)
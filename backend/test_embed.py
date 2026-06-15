import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

result = client.models.embed_content(
    model="models/gemini-embedding-001",
    contents="Hello world test",
    config=types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT")
)

embedding = result.embeddings[0].values
print(f"Dimension: {len(embedding)}")
print(f"First 5 values: {embedding[:5]}")
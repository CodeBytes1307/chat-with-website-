import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

print("Available generative models:\n")
for model in client.models.list():
    if "generateContent" in [m for m in (model.supported_actions or [])]:
        print(model.name)
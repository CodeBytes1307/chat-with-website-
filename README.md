# ChatWeb — Chat with a Website (RAG Application)

ChatWeb is a Retrieval-Augmented Generation (RAG) chatbot that answers questions
based on the content of a scraped website. It combines web scraping, text
chunking, vector embeddings, PostgreSQL + pgvector storage, and a LangChain-based
retrieval pipeline with a Next.js chat interface.

This project was built as part of an internship task to demonstrate an
end-to-end RAG application: scrape → chunk → embed → store → retrieve → answer.

---

## Features

- Scrapes multiple pages from a chosen website (Python documentation)
- Cleans and chunks the scraped content
- Generates embeddings using Google's Gemini embedding model
- Stores embeddings in PostgreSQL using the `pgvector` extension
- Retrieves the most relevant chunks for a given question using cosine similarity
- Generates grounded answers using Gemini, citing only the retrieved content
- Displays source URLs alongside each answer
- Chat interface built with Next.js, with chat history sidebar

---

## Tech Stack

**Backend**
- Python
- Requests + BeautifulSoup (scraping)
- LangChain + LangChain-Google-GenAI
- Google Gemini (LLM + embeddings)
- PostgreSQL + pgvector (vector storage)
- FastAPI (API layer)

**Frontend**
- Next.js (App Router)
- TypeScript
- Tailwind CSS v4
- lucide-react (icons)

---

## Architecture
User question

│

▼

Next.js frontend ──POST /ask──► FastAPI backend

│

▼

Convert question to embedding

│

▼

pgvector similarity search (PostgreSQL)

│

▼

Retrieve top-k relevant chunks

│

▼

Build prompt (context + question)

│

▼

Gemini LLM generates answer

│

▼

Return { answer, sources, chunks_used }

│

▼

Displayed in chat UI with sources

---

## Project Structure

WebScraper/

├── backend/

│   ├── scraper.py        # Scrapes pages from the target website

│   ├── chunker.py         # Cleans and splits content into chunks

│   ├── embedder.py         # Generates embeddings and stores them in PostgreSQL

│   ├── rag_pipeline.py     # Retrieval + answer generation logic

│   ├── api.py              # FastAPI server exposing /ask endpoint

│   └── db.py                # PostgreSQL connection helper

│

├── frontend/

│   └── app/

│       ├── page.tsx          # Chat UI

│       ├── layout.tsx          # App layout and metadata

│       └── globals.css          # Tailwind theme

│

├── .env                   # API keys and DB credentials (not committed)

├── pyproject.toml

└── README.md
---

## Setup Instructions

### Prerequisites

- Python 3.x with `uv` installed
- Node.js + npm
- PostgreSQL 17 with the `pgvector` extension
- A Google Gemini API key ([aistudio.google.com](https://aistudio.google.com))

### 1. Clone the repository

```bash
git clone https://github.com/CodeBytes1307/chat-with-website-.git
cd chat-with-website-
```

### 2. Backend setup

```bash
uv venv
source .venv/bin/activate
uv add requests beautifulsoup4 langchain langchain-google-genai \
   langchain-community psycopg2-binary pgvector python-dotenv \
   fastapi uvicorn google-genai
```

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_gemini_api_key_here

DB_HOST=localhost
DB_PORT=5432
DB_NAME=chatweb
DB_USER=your_postgres_username
DB_PASSWORD=your_postgres_password
```

### 3. Database setup

```bash
psql postgres
```

```sql
CREATE DATABASE chatweb;
\c chatweb
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE chunks (
    id SERIAL PRIMARY KEY,
    url TEXT NOT NULL,
    chunk_index INTEGER NOT NULL,
    content TEXT NOT NULL,
    embedding vector(3072)
);
```

### 4. Scrape, chunk, and embed content

```bash
cd backend
python embedder.py
```

This scrapes the target website, chunks the content, generates embeddings,
and stores everything in PostgreSQL.

### 5. Run the backend

```bash
uvicorn api:app --reload --port 8000
```

The API will be available at `http://localhost:8000`.
Interactive docs: `http://localhost:8000/docs`

### 6. Run the frontend

In a separate terminal:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000` in your browser.

---

## How It Works

1. **Scraping** (`scraper.py`) — Crawls the target website and extracts text
   content from each page.
2. **Chunking** (`chunker.py`) — Cleans the text (removes encoding artifacts,
   normalizes whitespace) and splits it into overlapping chunks for better
   retrieval.
3. **Embedding** (`embedder.py`) — Converts each chunk into a 3072-dimension
   vector using Gemini's embedding model and stores it in PostgreSQL alongside
   the source URL.
4. **Retrieval** (`rag_pipeline.py`) — When a question is asked, it's converted
   to an embedding and compared against stored chunks using cosine similarity
   (`pgvector`'s `<=>` operator) to find the most relevant content.
5. **Generation** — The retrieved chunks are passed to Gemini as context, along
   with instructions to answer only based on that context.
6. **API** (`api.py`) — FastAPI exposes a `/ask` endpoint that ties the pipeline
   together and returns the answer with source URLs.
7. **Frontend** (`page.tsx`) — A chat interface sends questions to the API and
   displays answers along with clickable source links.

---

## Notes

- The target website (currently Python's official documentation,
  `docs.python.org`) can be changed by modifying the scraping logic in
  `scraper.py`.
- Embeddings use Gemini's `gemini-embedding-001` model (3072 dimensions).
- The LLM used for answer generation is `gemini-2.0-flash-lite` (configurable
  in `rag_pipeline.py`).

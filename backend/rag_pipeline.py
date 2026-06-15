import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import psycopg2
from db import get_connection
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage

load_dotenv()

# -----------------------------------------------
# CONFIG
# -----------------------------------------------
EMBEDDING_MODEL = "models/gemini-embedding-001"
LLM_MODEL = "gemini-2.5-flash"
TOP_K = 5  # how many chunks to retrieve per question

client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

# Initialize the Gemini LLM via LangChain
llm = ChatGoogleGenerativeAI(
    model=LLM_MODEL,
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0.2  # low = more factual, less creative
)


def get_query_embedding(question):
    """Convert the user's question into a vector"""
    result = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=question,
        config=types.EmbedContentConfig(task_type="RETRIEVAL_QUERY")
        # Note: RETRIEVAL_QUERY for questions, RETRIEVAL_DOCUMENT for chunks
    )
    return result.embeddings[0].values


def retrieve_relevant_chunks(question, top_k=TOP_K):
    """
    Find the most semantically similar chunks to the question
    using pgvector's cosine similarity search
    """
    question_embedding = get_query_embedding(question)

    conn = get_connection()
    cur = conn.cursor()

    # pgvector uses <=> for cosine distance (lower = more similar)
    cur.execute(
        """
        SELECT url, chunk_index, content,
               1 - (embedding <=> %s::vector) AS similarity
        FROM chunks
        ORDER BY embedding <=> %s::vector
        LIMIT %s
        """,
        (question_embedding, question_embedding, top_k)
    )

    rows = cur.fetchall()
    cur.close()
    conn.close()

    # Format results
    chunks = []
    for row in rows:
        chunks.append({
            "url": row[0],
            "chunk_index": row[1],
            "content": row[2],
            "similarity": round(row[3], 4)
        })

    return chunks


def build_prompt(question, chunks):
    """
    Build the prompt that gets sent to Gemini.
    The chunks are injected as context so Gemini
    answers based ONLY on the scraped content.
    """
    context = ""
    for i, chunk in enumerate(chunks):
        context += f"\n--- Source {i+1}: {chunk['url']} ---\n"
        context += chunk["content"]
        context += "\n"

    system_prompt = """You are a helpful assistant that answers questions 
about Python documentation. Answer ONLY based on the provided context. 
If the answer is not in the context, say "I don't have enough information 
from the indexed content to answer this." Do not make up answers."""

    user_prompt = f"""Context from Python documentation:
{context}

Question: {question}

Answer based only on the context above:"""

    return system_prompt, user_prompt


def ask(question):
    """
    Main function — takes a question, retrieves chunks,
    generates an answer, returns answer + sources
    """
    print(f"\n🔍 Question: {question}")

    # Step 1: Retrieve relevant chunks
    chunks = retrieve_relevant_chunks(question)
    print(f"📚 Retrieved {len(chunks)} chunks")

    # Step 2: Build the prompt
    system_prompt, user_prompt = build_prompt(question, chunks)

    # Step 3: Send to Gemini via LangChain
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt)
    ]
    response = llm.invoke(messages)
    answer = response.content

    # Step 4: Collect unique source URLs
    sources = list(set([chunk["url"] for chunk in chunks]))

    return {
        "question": question,
        "answer": answer,
        "sources": sources,
        "chunks_used": chunks
    }


# Test it
if __name__ == "__main__":
    test_questions = [
        "What is Python used for?",
        "How do I install Python modules?",
        "What are Python HOWTOs?"
    ]

    for question in test_questions:
        result = ask(question)
        print(f"\n{'='*60}")
        print(f"Q: {result['question']}")
        print(f"\nA: {result['answer']}")
        print(f"\n📎 Sources:")
        for source in result['sources']:
            print(f"   - {source}")
        print(f"{'='*60}")
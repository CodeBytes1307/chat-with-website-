from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from rag_pipeline import ask
import uvicorn

# -----------------------------------------------
# App setup
# -----------------------------------------------
app = FastAPI(
    title="Chat with Python Docs API",
    description="RAG-based chatbot over Python documentation",
    version="1.0.0"
)

# CORS — allows the Next.js frontend to talk to this API
# Without this, the browser will block requests from localhost:3000
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Next.js default port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------------------------
# Request/Response models
# -----------------------------------------------
class QuestionRequest(BaseModel):
    question: str

class ChunkInfo(BaseModel):
    url: str
    chunk_index: int
    content: str
    similarity: float

class AnswerResponse(BaseModel):
    question: str
    answer: str
    sources: list[str]
    chunks_used: list[ChunkInfo]


# -----------------------------------------------
# Routes
# -----------------------------------------------
@app.get("/health")
def health_check():
    """Quick check to confirm the server is running"""
    return {"status": "ok", "message": "Server is running!"}


@app.post("/ask", response_model=AnswerResponse)
def ask_question(request: QuestionRequest):
    """
    Main endpoint — takes a question and returns
    an answer grounded in the scraped content
    """
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    try:
        result = ask(request.question)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# -----------------------------------------------
# Run the server
# -----------------------------------------------
if __name__ == "__main__":
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
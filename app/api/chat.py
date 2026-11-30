from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.ai.rag import ask_museum

router = APIRouter()

class ChatRequest(BaseModel):
    question: str
    object_id: str | None = None
    session_id: str | None = None

class ChatResponse(BaseModel):
    success: bool
    object_id: str | None
    answer: str
    sources: list[str]

@router.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    try:
        answer, sources = ask_museum(req.question, req.object_id)
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Museum AI service is unavailable: {exc}",
        ) from exc
    return ChatResponse(
        success=True,
        object_id=req.object_id,
        answer=answer,
        sources=sources
    )
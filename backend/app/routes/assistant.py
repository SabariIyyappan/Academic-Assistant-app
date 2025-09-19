from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.db import get_db
from app.services.llm import run_assistant

router = APIRouter()


@router.post("/chat")
async def chat_with_assistant(user_id: str, query: str, db: Session = Depends(get_db)):
    reply = await run_assistant(user_id, query, db)
    return {"reply": reply}

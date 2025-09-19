from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.db import get_db
from app.services.gmail import get_unread_emails
from app.schemas.gmail import GmailDigest

router = APIRouter()


@router.get("/unread", response_model=GmailDigest)
async def fetch_unread(email: str, db: Session = Depends(get_db)):
    """
    Fetch unread emails for the given user email.
    """
    result = await get_unread_emails(db, email)
    return result

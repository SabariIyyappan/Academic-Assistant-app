from app.services.gmail import get_unread_emails
from sqlalchemy.orm import Session


async def gmail_retrieval_tool(db: Session, email: str):
    """
    Tool: fetch unread emails and return a digest.
    """
    data = await get_unread_emails(db, email)
    if "error" in data:
        return {"error": data["error"]}
    return {"emails": data["emails"]}

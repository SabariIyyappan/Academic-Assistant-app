from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.db import get_db, Base, engine
from app.services.auth import exchange_code_for_tokens
from app.schemas.auth import GoogleAuthResponse
import urllib.parse

router = APIRouter()

# Create DB tables
Base.metadata.create_all(bind=engine)


@router.get("/google/login")
async def google_login():
    """
    Returns the Google login URL for the client app.
    """
    scopes = [
        "openid",
        "email",
        "profile",
        "https://www.googleapis.com/auth/calendar",
        "https://www.googleapis.com/auth/gmail.readonly"
    ]
    scope_str = urllib.parse.quote(" ".join(scopes))
    return {
        "login_url": (
            f"https://accounts.google.com/o/oauth2/v2/auth"
            f"?client_id={settings.GOOGLE_CLIENT_ID}"
            f"&redirect_uri={settings.GOOGLE_REDIRECT_URI}"
            f"&response_type=code"
            f"&scope={scope_str}"
            f"&access_type=offline&prompt=consent"
        )
    }


@router.get("/google/callback", response_model=GoogleAuthResponse)
async def google_callback(
    request: Request, code: str, db: Session = Depends(get_db)
        ):
    """
    Callback endpoint Google redirects to after user consents.
    Exchanges code for tokens and saves user in DB.
    """
    user = await exchange_code_for_tokens(db, code)

    return GoogleAuthResponse(
        access_token=user.google_access_token,
        refresh_token=user.google_refresh_token,
        email=user.email
    )

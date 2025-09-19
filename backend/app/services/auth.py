import httpx
from datetime import datetime, timedelta
from app.core.config import settings
from app.models.user import User
from sqlalchemy.orm import Session

GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v2/userinfo"


async def exchange_code_for_tokens(db: Session, code: str):
    """
    Exchange Google OAuth code for tokens, get user info, and store in DB.
    """
    data = {
        "code": code,
        "client_id": settings.GOOGLE_CLIENT_ID,
        "client_secret": settings.GOOGLE_CLIENT_SECRET,
        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        "grant_type": "authorization_code",
    }

    async with httpx.AsyncClient() as client:
        token_res = await client.post(GOOGLE_TOKEN_URL, data=data)
        token_res.raise_for_status()
        tokens = token_res.json()

        # Get user info
        headers = {"Authorization": f"Bearer {tokens['access_token']}"}
        userinfo_res = await client.get(GOOGLE_USERINFO_URL, headers=headers)
        userinfo_res.raise_for_status()
        userinfo = userinfo_res.json()

    print("Google userinfo response:", userinfo)  # Add this for debugging
    print("Google token response:", tokens)

    email = userinfo.get("email")
    if not email:
        raise ValueError("Email not found in Google userinfo response")

    # Save user in DB (upsert)
    user = db.query(User).filter(User.email == userinfo["email"]).first()
    if not user:
        user = User(
            email=userinfo["email"],
            google_access_token=tokens["access_token"],
            google_refresh_token=tokens.get(
                "refresh_token", None),
            google_token_expiry=str(
                datetime.utcnow() + timedelta(seconds=tokens["expires_in"])
            )
        )
        db.add(user)
    else:
        user.google_access_token = tokens["access_token"]
        if "refresh_token" in tokens:
            user.google_refresh_token = tokens["refresh_token"]
        user.google_token_expiry = str(
            datetime.utcnow() + timedelta(seconds=tokens["expires_in"])
            )

    db.commit()
    db.refresh(user)

    return user


async def refresh_access_token(db: Session, user: User):
    """
    Refresh Google access token using stored refresh_token.
    Updates user in DB and returns new access_token.
    """
    if not user.google_refresh_token:
        raise Exception("No refresh token available for user")

    data = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "client_secret": settings.GOOGLE_CLIENT_SECRET,
        "refresh_token": user.google_refresh_token,
        "grant_type": "refresh_token",
    }

    async with httpx.AsyncClient() as client:
        res = await client.post(GOOGLE_TOKEN_URL, data=data)
        res.raise_for_status()
        tokens = res.json()

    # Update user in DB
    user.google_access_token = tokens["access_token"]
    user.google_token_expiry = str(datetime.utcnow() + timedelta(seconds=tokens["expires_in"]))
    db.commit()
    db.refresh(user)

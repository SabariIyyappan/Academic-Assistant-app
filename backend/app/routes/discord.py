from fastapi import APIRouter
import httpx
from app.core.config import settings

router = APIRouter()

DISCORD_API_BASE = "https://discord.com/api/v10"


@router.post("/send")
async def send_message(channel_id: str, message: str):
    """
    Send a message to a Discord channel using the bot token.
    """
    url = f"{DISCORD_API_BASE}/channels/{channel_id}/messages"
    headers = {"Authorization": f"Bot {settings.DISCORD_BOT_TOKEN}"}
    data = {"content": message}

    async with httpx.AsyncClient() as client:
        r = await client.post(url, json=data, headers=headers)

    if r.status_code != 200 and r.status_code != 201:
        return {"error": r.json()}

    return {"status": "Message sent!", "data": r.json()}

import httpx
import base64
from bs4 import BeautifulSoup
from sqlalchemy.orm import Session
from datetime import datetime
from app.models.user import User
from app.services.auth import refresh_access_token

GMAIL_API_BASE = "https://www.googleapis.com/gmail/v1"

EXCLUDED_LABELS = ["promotions", "social", "updates"]


def clean_text(raw_html: str) -> str:
    """
    Remove HTML tags, CSS, scripts and return clean text.
    """
    soup = BeautifulSoup(raw_html, "html.parser")

    # Remove script and style elements
    for tag in soup(["script", "style"]):
        tag.decompose()

    # Get text with newlines
    text = soup.get_text(separator="\n", strip=True)

    # Collapse excessive blank lines
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return "\n".join(lines)


def decode_body(payload):
    """
    Extract plain text body from Gmail message payload.
    Handles nested multipart structures and cleans HTML if needed.
    """

    def _decode_part(part):
        if part.get("body", {}).get("data"):
            data = part["body"]["data"]
            decoded = base64.urlsafe_b64decode(data.encode("UTF-8")).decode("UTF-8", errors="ignore")
            return clean_text(decoded) if part["mimeType"] == "text/html" else decoded

        if "parts" in part:  # recursion for nested parts
            for sub_part in part["parts"]:
                result = _decode_part(sub_part)
                if result:
                    return result
        return None

    return _decode_part(payload) or "(No body found)"


async def get_unread_emails(db: Session, email: str):
    """
    Fetch unread emails from Gmail API for the given email.
    """
    user: User = db.query(User).filter(User.email == email).first()
    if not user:
        return {"error": "User not found"}

    # Check token expiry
    if datetime.utcnow() >= datetime.fromisoformat(user.google_token_expiry):
        await refresh_access_token(db, user)

    headers = {"Authorization": f"Bearer {user.google_access_token}"}

    # excluded_labels_query = " ".join([f"-category:{label}" for label in EXCLUDED_LABELS])
    # print(f"Excluded labels query: {excluded_labels_query}")
    # query = f"is:unread {excluded_labels_query}"

    query = "is:unread"

    async with httpx.AsyncClient() as client:
        res = await client.get(
            f"{GMAIL_API_BASE}/users/me/messages?q={query}",
            headers=headers
        )

        if res.status_code != 200:
            return {"error": res.json()}

        messages = res.json().get("messages", [])

        email_details = []

        for msg in messages[:2]:

            msg_res = await client.get(f"{GMAIL_API_BASE}/users/me/messages/{msg['id']}", headers=headers)
            if msg_res.status_code == 200:
                msg_data = msg_res.json()

                headers_list = msg_data["payload"].get("headers", [])
                subject = next((h["value"] for h in headers_list if h["name"] == "Subject"), "No Subject")
                from_ = next((h["value"] for h in headers_list if h["name"] == "From"), "Unknown Sender")
                labelids = msg_data.get("labelIds", [])
                body_text = decode_body(msg_data["payload"])
                received_at = datetime.fromtimestamp(int(msg_data["internalDate"]) / 1000).isoformat()
                email_details.append({
                    "subject": subject,
                    "from": from_,
                    "body": body_text,
                    "received_at": received_at
                })

    return {"count": len(email_details), "emails": email_details}

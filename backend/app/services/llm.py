from groq import AsyncGroq
from app.core.config import settings
from app.models.user import User
# from app.memory.db_memory import get_user_history, save_user_message
from app.services.tools import gmail_retrieval_tool
from sqlalchemy.orm import Session

client = AsyncGroq(api_key=settings.GROQ_API_KEY)


async def classify_intent(query: str) -> str:
    """
    Ask model to classify user query into one of the supported intents.
    """
    system_prompt = """
    You are an intent classifier.
    Possible intents:
    - gmail_related_queries → user wants unread email digest or Gmail summary or anything related to his/her email where you need to access user's Gmail data
    - calendar → user wants to read/create/edit calendar events
    - memory → user wants to recall or continue past conversations
    - general_chat → general question/answer, chit-chat, facts

    Respond with ONLY one intent name.
    """

    response = await client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query},
        ],
        max_completion_tokens=10,
    )

    return response.choices


async def handle_gmail_requests(user_id: str, query: str, db: Session):
    # Retrieve Gmail data (e.g., unread emails, summaries) from the Gmail retrieval tool.
    user_obj: User = db.query(User).filter(User.id == user_id).first()
    email = user_obj.email if user_obj else None
    if not email:
        return "Error: User email not found. Please link your Google account"
    gmail_data = await gmail_retrieval_tool(db, email)
    print(f"Gmail data retrieved: {gmail_data}")

    response = await client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": "You are a helpful personal assistant with access to a user's unread Gmail inbox."
            },

            {
                "role": "user",
                "content": f"Here are the user's emails:\n{gmail_data}\n\nSummarize the requested emails concisely in a clear and simple format. Focus on key points only. Provide a bullet-point list with the most important details from each email, keeping it short and to the point, like this:\n1. [Key point from email 1]\n2. [Key point from email 2]\n\nDo not include extra information, just the essentials. If the user asks for anything else related to mails, answer based on the retrieved data. "
            },

            {
                "role": "user",
                "content": query
            },
        ],
        temperature=0.5,
        max_completion_tokens=1000,
        # Enable streaming in production for better UX
    )

    return response


async def handle_general_chat(query: str):
    response = await client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": "You are a helpful personal assistant."
            },
            {
                "role": "user",
                "content": query
            },
        ],
        temperature=0.5,
        max_completion_tokens=150,
        # Enable streaming in production for better UX
    )

    return response


async def run_assistant(user_id: str, query: str, db: Session):
    """
    Assistant brain that routes user queries to tools or general chat.
    """
    intent = await classify_intent(query)
    intent = intent[0].message.content if intent and len(intent) > 0 else None
    print(f"Classified intent: {intent}")

    if intent == "gmail_related_queries":
        response = await handle_gmail_requests(user_id, query, db)

    elif intent == "general_chat":
        response = await handle_general_chat(query)

    else:
        # Handle case if intent is not recognized
        return "Sorry, I don't handle such requests yet. Let me knwow if you need help with anything else."

    message = response.choices[0].message
    return message.content

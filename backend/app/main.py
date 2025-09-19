from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import auth, discord, gmail, assistant
import uvicorn

app = FastAPI(title="AI Assistant Backend", version="0.1.0")

# CORS (allow mobile app to talk to backend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO: restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(discord.router, prefix="/discord", tags=["discord"])
app.include_router(gmail.router, prefix="/gmail", tags=["gmail"])
app.include_router(assistant.router, prefix="/assistant", tags=["assistant"])


@app.get("/")
def root():
    return {"message": "AI Assistant Backend is running 🚀"}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

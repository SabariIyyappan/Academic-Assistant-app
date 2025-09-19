from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # General
    PROJECT_NAME: str = "AI Assistant"
    API_V1_STR: str = "/api"

    # Google OAuth
    GOOGLE_CLIENT_ID: str
    GOOGLE_CLIENT_SECRET: str
    GOOGLE_REDIRECT_URI: str = "https://localhost:8000/auth/google/callback"
    OPENAI_API_KEY: str
    GROQ_API_KEY: str

    # Discord
    DISCORD_BOT_TOKEN: str

    class Config:
        env_file = ".env"


settings = Settings()

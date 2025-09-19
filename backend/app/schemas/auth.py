from pydantic import BaseModel


class GoogleAuthResponse(BaseModel):
    access_token: str
    refresh_token: str
    email: str

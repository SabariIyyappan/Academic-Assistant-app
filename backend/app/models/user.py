from sqlalchemy import Column, Integer, String
from app.core.db import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    google_access_token = Column(String, nullable=False)
    google_refresh_token = Column(String, nullable=False)
    google_token_expiry = Column(String, nullable=False)  # store as ISO string

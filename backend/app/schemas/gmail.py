from pydantic import BaseModel, Field
from typing import List


class EmailItem(BaseModel):
    subject: str
    from_: str = Field(..., alias="from")
    body: str
    received_at: str


class GmailDigest(BaseModel):
    count: int
    emails: List[EmailItem]

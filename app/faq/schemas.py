# app/faq/schemas.py
from pydantic import BaseModel

class AskRequest(BaseModel):
    question: str
    follow_up: bool = False

class AskResponse(BaseModel):
    answer: str

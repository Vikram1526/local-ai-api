from datetime import datetime
from pydantic import BaseModel, ConfigDict


class NoteIn(BaseModel):
    title: str
    content: str


class NoteOut(BaseModel):
    id: int
    title: str
    content: str

    model_config = ConfigDict(from_attributes=True)


class Question(BaseModel):
    question: str


class QAHistoryOut(BaseModel):
    id: int
    question: str
    answer: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

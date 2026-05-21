from typing import Optional
from pydantic import BaseModel


class PaperCreate(BaseModel):
    title: Optional[str] = None
    authors: Optional[str] = None
    year: Optional[int] = None
    custom_note: Optional[str] = ""
    user_tags: Optional[str] = ""


class PaperResponse(BaseModel):
    id: int
    title: str
    authors: str
    year: Optional[int]
    status: str
    auto_tags: str
    user_tags: str


class AskRequest(BaseModel):
    question: str


class CompareRequest(BaseModel):
    paper_ids: list[int]
    prompt: str = "请比较这些论文的实验设置、基线与结果。"

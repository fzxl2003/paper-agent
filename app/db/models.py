from datetime import datetime
from typing import Optional
from sqlmodel import Field, SQLModel


class Paper(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    authors: str = ""
    year: Optional[int] = None
    source_pdf: str
    parsed_markdown: str = ""
    custom_note: str = ""
    auto_tags: str = ""
    user_tags: str = ""
    status: str = "uploaded"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

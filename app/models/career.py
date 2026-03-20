from sqlmodel import SQLModel, Field
from datetime import datetime
from typing import Optional

class Career(SQLModel, table=True):
    __tablename__ = "careers"

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    department: str
    location: str
    employment_type: str  # Full-time, Contract, Part-time
    description: str = Field(default="")
    published: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = Field(default=None)

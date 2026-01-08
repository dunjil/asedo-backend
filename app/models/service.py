from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON, Text
from datetime import datetime
from typing import Optional, Dict, Any

class Service(SQLModel, table=True):
    __tablename__ = "services"

    # Primary Key
    id: Optional[int] = Field(default=None, primary_key=True)

    # Core Fields
    slug: str = Field(unique=True, index=True, max_length=250)
    title: str = Field(max_length=300, index=True)
    subtitle: str = Field(max_length=500)
    excerpt: str = Field(sa_column=Column(Text))
    image: str = Field(max_length=500)
    contact_email: str = Field(max_length=200)

    # Complex Content Field (JSON)
    content: Dict[str, Any] = Field(sa_column=Column(JSON))

    # Publishing & Ordering
    published: bool = Field(default=False, index=True)
    order: int = Field(default=0, index=True)

    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

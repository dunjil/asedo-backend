from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime


class TeamMember(SQLModel, table=True):
    __tablename__ = "team_members"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=200, index=True)
    title: str = Field(max_length=200)  # Position/role
    image_url: Optional[str] = Field(default=None, max_length=500)
    bio: Optional[str] = Field(default=None)  # Optional biography
    order: int = Field(default=0)  # For custom ordering
    published: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

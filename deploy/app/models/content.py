from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime


class ContentSettings(SQLModel, table=True):
    __tablename__ = "content_settings"

    id: Optional[int] = Field(default=None, primary_key=True)
    vision: Optional[str] = Field(default=None)
    mission: Optional[str] = Field(default=None)
    about_text: Optional[str] = Field(default=None)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "vision": "To be Africa's leading integrated energy company",
                "mission": "Providing sustainable energy solutions across the continent"
            }
        }

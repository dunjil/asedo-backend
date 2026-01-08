from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON
from typing import Optional, List
from datetime import datetime


class Project(SQLModel, table=True):
    __tablename__ = "projects"

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(max_length=200, index=True)
    slug: str = Field(unique=True, index=True, max_length=250)
    description: str
    image_url: Optional[str] = Field(default=None, max_length=500)  # Keep for backward compatibility
    images: Optional[List[str]] = Field(default=None, sa_column=Column(JSON))  # New: array of image URLs
    category: Optional[str] = Field(default=None, max_length=100)
    status: str = Field(default="completed", max_length=50)  # completed, ongoing, planned
    location: Optional[str] = Field(default=None, max_length=200)
    year: Optional[int] = Field(default=None)
    client: Optional[str] = Field(default=None, max_length=200)
    featured: bool = Field(default=False)
    display_order: int = Field(default=0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Offshore Drilling Platform Installation",
                "slug": "offshore-drilling-platform",
                "description": "Complete installation of offshore drilling infrastructure",
                "image_url": "/uploads/projects/offshore-platform.jpg",
                "images": [
                    "/uploads/projects/offshore-platform-1.jpg",
                    "/uploads/projects/offshore-platform-2.jpg",
                    "/uploads/projects/offshore-platform-3.jpg"
                ],
                "category": "Offshore Drilling",
                "status": "completed",
                "location": "Gulf of Guinea",
                "year": 2024,
                "client": "National Oil Company",
                "featured": True,
                "display_order": 1
            }
        }

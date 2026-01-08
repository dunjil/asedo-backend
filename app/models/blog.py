from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime


class BlogPost(SQLModel, table=True):
    __tablename__ = "blog_posts"

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(max_length=200, index=True)
    slug: str = Field(unique=True, index=True, max_length=250)
    content: str
    excerpt: Optional[str] = Field(default=None, max_length=500)
    image_url: Optional[str] = Field(default=None, max_length=500)
    author: str = Field(default="Admin", max_length=100)
    category: Optional[str] = Field(default=None, max_length=100)
    tags: Optional[str] = Field(default=None)  # Comma-separated tags
    published: bool = Field(default=False)
    featured: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "title": "The Future of Energy in Africa",
                "slug": "future-of-energy-africa",
                "content": "Full blog content here...",
                "excerpt": "A brief overview of the energy landscape",
                "image_url": "/uploads/blog/energy-africa.jpg",
                "author": "Admin",
                "category": "Industry Insights",
                "tags": "energy,africa,sustainability",
                "published": True,
                "featured": False
            }
        }

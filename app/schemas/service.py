from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime

class ServiceBase(BaseModel):
    slug: str
    title: str
    subtitle: str
    excerpt: str
    image: str
    contact_email: EmailStr
    content: Dict[str, Any]
    published: bool = False
    order: int = 0

class ServiceCreate(ServiceBase):
    pass

class ServiceUpdate(BaseModel):
    slug: Optional[str] = None
    title: Optional[str] = None
    subtitle: Optional[str] = None
    excerpt: Optional[str] = None
    image: Optional[str] = None
    contact_email: Optional[EmailStr] = None
    content: Optional[Dict[str, Any]] = None
    published: Optional[bool] = None
    order: Optional[int] = None

class ServiceResponse(ServiceBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

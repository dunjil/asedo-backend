from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class CareerBase(BaseModel):
    title: str
    department: str
    location: str
    employment_type: str
    description: str = ""
    published: bool = False

class CareerCreate(CareerBase):
    pass

class CareerUpdate(BaseModel):
    title: Optional[str] = None
    department: Optional[str] = None
    location: Optional[str] = None
    employment_type: Optional[str] = None
    description: Optional[str] = None
    published: Optional[bool] = None
    created_at: Optional[datetime] = None

class Career(CareerBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

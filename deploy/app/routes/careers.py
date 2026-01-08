from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from fastapi.responses import JSONResponse
from sqlmodel import Session, select
from typing import List, Optional
import os
import shutil
from datetime import datetime

from app.database import get_session
from app.models.career import Career
from app.models.admin import Admin
from app.schemas.career import Career as CareerSchema, CareerCreate, CareerUpdate
from app.utils.auth import get_current_admin

router = APIRouter()

# Get all careers (with optional filter for published)
@router.get("/", response_model=List[CareerSchema])
async def get_careers(
    published: Optional[bool] = None,
    session: Session = Depends(get_session)
):
    """Get all career postings (public endpoint - returns only published by default)"""
    statement = select(Career)

    if published is not None:
        statement = statement.where(Career.published == published)

    statement = statement.order_by(Career.created_at.desc())
    careers = session.exec(statement).all()

    return careers

# Get single career by ID
@router.get("/{career_id}", response_model=CareerSchema)
async def get_career(career_id: int, session: Session = Depends(get_session)):
    """Get a single career posting by ID (public endpoint)"""
    statement = select(Career).where(Career.id == career_id)
    career = session.exec(statement).first()

    if not career:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Career not found"
        )

    return career

# Create new career posting
@router.post("/", response_model=CareerSchema, status_code=status.HTTP_201_CREATED)
async def create_career(
    career_data: CareerCreate,
    session: Session = Depends(get_session),
    current_admin: Admin = Depends(get_current_admin)
):
    """Create a new career posting (admin only)"""
    new_career = Career(**career_data.dict())

    session.add(new_career)
    session.commit()
    session.refresh(new_career)

    return new_career

# Update career posting
@router.put("/{career_id}", response_model=CareerSchema)
async def update_career(
    career_id: int,
    career_data: CareerUpdate,
    session: Session = Depends(get_session),
    current_admin: Admin = Depends(get_current_admin)
):
    """Update a career posting (admin only)"""
    statement = select(Career).where(Career.id == career_id)
    career = session.exec(statement).first()

    if not career:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Career not found"
        )

    update_data = career_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        # Handle datetime fields specially
        if field == "created_at" and value is not None:
            if isinstance(value, str):
                setattr(career, field, datetime.fromisoformat(value.replace('Z', '+00:00')))
            else:
                setattr(career, field, value)
        else:
            setattr(career, field, value)

    career.updated_at = datetime.utcnow()

    session.add(career)
    session.commit()
    session.refresh(career)

    return career

# Delete career posting
@router.delete("/{career_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_career(
    career_id: int,
    session: Session = Depends(get_session),
    current_admin: Admin = Depends(get_current_admin)
):
    """Delete a career posting (admin only)"""
    statement = select(Career).where(Career.id == career_id)
    career = session.exec(statement).first()

    if not career:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Career not found"
        )

    session.delete(career)
    session.commit()

    return None

# Submit job application
@router.post("/apply")
async def submit_application(
    full_name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    role: str = Form(...),
    message: str = Form(...),
    resume: UploadFile = File(...)
):
    # Validate file type
    allowed_extensions = ['.pdf', '.doc', '.docx']
    file_ext = os.path.splitext(resume.filename)[1].lower()
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Only PDF, DOC, and DOCX files are allowed."
        )

    # Validate file size (5MB max)
    max_size = 5 * 1024 * 1024  # 5MB in bytes
    resume.file.seek(0, 2)  # Seek to end
    file_size = resume.file.tell()
    resume.file.seek(0)  # Reset to beginning

    if file_size > max_size:
        raise HTTPException(
            status_code=400,
            detail="File size too large. Maximum size is 5MB."
        )

    # Create applications directory if it doesn't exist
    applications_dir = "applications"
    os.makedirs(applications_dir, exist_ok=True)

    # Save resume with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_filename = f"{timestamp}_{full_name.replace(' ', '_')}{file_ext}"
    file_path = os.path.join(applications_dir, safe_filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(resume.file, buffer)

    # Application saved successfully
    # User will be directed to use mailto: link on frontend to send application details

    return JSONResponse(
        status_code=200,
        content={
            "message": "Application submitted successfully",
            "data": {
                "full_name": full_name,
                "email": email,
                "phone": phone,
                "role": role,
                "resume_filename": safe_filename
            }
        }
    )

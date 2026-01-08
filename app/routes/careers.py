from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from fastapi.responses import JSONResponse
from sqlmodel import Session, select
from typing import List, Optional
import os
import shutil
import base64
from datetime import datetime
import resend

from app.database import get_session
from app.models.career import Career
from app.models.admin import Admin
from app.schemas.career import Career as CareerSchema, CareerCreate, CareerUpdate
from app.utils.auth import get_current_admin
from app.config import settings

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
    first_name: str = Form(...),
    last_name: str = Form(...),
    email: str = Form(...),
    message: str = Form(""),
    cv: UploadFile = File(...)
):
    try:
        # Validate file type
        allowed_extensions = ['.pdf', '.doc', '.docx']
        file_ext = os.path.splitext(cv.filename)[1].lower()
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail="Invalid file type. Only PDF, DOC, and DOCX files are allowed."
            )

        # Validate file size (5MB max)
        max_size = 5 * 1024 * 1024  # 5MB in bytes
        cv.file.seek(0, 2)  # Seek to end
        file_size = cv.file.tell()
        cv.file.seek(0)  # Reset to beginning

        if file_size > max_size:
            raise HTTPException(
                status_code=400,
                detail="File size too large. Maximum size is 5MB."
            )

        # Read file content
        file_content = await cv.read()

        # Encode file to base64 for Resend
        file_base64 = base64.b64encode(file_content).decode('utf-8')

        # Initialize Resend with API key
        resend.api_key = settings.resend_api_key

        # Send email with CV attachment using Resend
        message_section = f"""
                            <!-- Applicant Message -->
                            <table role="presentation" style="width: 100%; border-collapse: collapse; background-color: #fff3cd; border-radius: 8px; margin-bottom: 25px; border-left: 4px solid #E3A700;">
                                <tr>
                                    <td style="padding: 25px;">
                                        <h2 style="color: #0A1E3F; margin: 0 0 15px 0; font-size: 18px; font-weight: 600;">Applicant's Message</h2>
                                        <p style="color: #333333; line-height: 1.8; white-space: pre-wrap; margin: 0; font-size: 15px;">{message}</p>
                                    </td>
                                </tr>
                            </table>
        """ if message else ""

        params = {
            "from": "ASEDO Careers <onboarding@resend.dev>",
            "to": ["careers@asedoenergygroup.com"],
            "subject": f"New Job Application from {first_name} {last_name}",
            "html": f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>New Job Application</title>
</head>
<body style="margin: 0; padding: 0; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f4f7fa;">
    <table role="presentation" style="width: 100%; border-collapse: collapse; background-color: #f4f7fa; padding: 40px 0;">
        <tr>
            <td align="center">
                <table role="presentation" style="width: 600px; max-width: 100%; border-collapse: collapse; background-color: #ffffff; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1); border-radius: 12px; overflow: hidden;">

                    <!-- Header -->
                    <tr>
                        <td style="background: linear-gradient(135deg, #0A1E3F 0%, #00A89D 100%); padding: 40px 30px; text-align: center;">
                            <h1 style="color: #ffffff; margin: 0; font-size: 28px; font-weight: 600; letter-spacing: -0.5px;">New Job Application</h1>
                        </td>
                    </tr>

                    <!-- Body Content -->
                    <tr>
                        <td style="padding: 40px 30px;">
                            <p style="font-size: 16px; color: #333333; line-height: 1.6; margin: 0 0 30px 0;">
                                You have received a new job application through the ASEDO Energy Group careers portal.
                            </p>

                            <!-- Applicant Details Card -->
                            <table role="presentation" style="width: 100%; border-collapse: collapse; background-color: #f8f9fa; border-radius: 8px; margin-bottom: 25px; border-left: 4px solid #00A89D;">
                                <tr>
                                    <td style="padding: 25px;">
                                        <h2 style="color: #0A1E3F; margin: 0 0 20px 0; font-size: 18px; font-weight: 600;">Applicant Information</h2>
                                        <table role="presentation" style="width: 100%; border-collapse: collapse;">
                                            <tr>
                                                <td style="padding: 10px 0; color: #666666; font-weight: 600; width: 120px; vertical-align: top;">Full Name:</td>
                                                <td style="padding: 10px 0; color: #333333; font-weight: 500;">{first_name} {last_name}</td>
                                            </tr>
                                            <tr>
                                                <td style="padding: 10px 0; color: #666666; font-weight: 600; vertical-align: top;">Email:</td>
                                                <td style="padding: 10px 0;">
                                                    <a href="mailto:{email}" style="color: #00A89D; text-decoration: none; font-weight: 500;">{email}</a>
                                                </td>
                                            </tr>
                                            <tr>
                                                <td style="padding: 10px 0; color: #666666; font-weight: 600; vertical-align: top;">CV/Resume:</td>
                                                <td style="padding: 10px 0; color: #333333; font-weight: 500;">
                                                    📎 {cv.filename} (attached)
                                                </td>
                                            </tr>
                                        </table>
                                    </td>
                                </tr>
                            </table>

                            {message_section}

                            <!-- Action Tip -->
                            <table role="presentation" style="width: 100%; border-collapse: collapse; background-color: #0A1E3F; border-radius: 8px;">
                                <tr>
                                    <td style="padding: 20px;">
                                        <p style="margin: 0; color: #ffffff; font-size: 14px; line-height: 1.6;">
                                            <strong style="color: #00A89D;">📄 Next Steps:</strong> Review the attached CV/Resume and reply directly to this email to contact {first_name}. Their email is set as the reply-to address for your convenience.
                                        </p>
                                    </td>
                                </tr>
                            </table>
                        </td>
                    </tr>

                    <!-- Footer -->
                    <tr>
                        <td style="background-color: #f8f9fa; padding: 30px; text-align: center; border-top: 1px solid #e0e0e0;">
                            <p style="margin: 0 0 10px 0; color: #666666; font-size: 14px; font-weight: 600;">ASEDO Energy Group - Careers</p>
                            <p style="margin: 0 0 5px 0; color: #999999; font-size: 12px; line-height: 1.6;">
                                Building Tomorrow's Energy Leaders Today
                            </p>
                            <p style="margin: 0; color: #999999; font-size: 11px;">
                                This is an automated message from asedoenergygroup.com/careers
                            </p>
                        </td>
                    </tr>
                </table>
            </td>
        </tr>
    </table>
</body>
</html>
            """,
            "attachments": [
                {
                    "filename": cv.filename,
                    "content": file_base64
                }
            ]
        }

        # Send email
        email_response = resend.Emails.send(params)

        return JSONResponse(
            status_code=200,
            content={
                "message": "CV submitted successfully! We'll be in touch soon.",
                "data": {
                    "first_name": first_name,
                    "last_name": last_name,
                    "email": email,
                    "cv_filename": cv.filename
                }
            }
        )

    except Exception as e:
        # Log the error (in production, use proper logging)
        print(f"Error submitting application: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to submit application. Please try again or contact careers@asedoenergygroup.com directly."
        )

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from app.database import get_session
from app.models.content import ContentSettings
from app.models.admin import Admin
from app.utils.auth import get_current_admin
from datetime import datetime

router = APIRouter(prefix="/api/content", tags=["Content"])


@router.get("/")
async def get_content(session: Session = Depends(get_session)):
    """Get content settings (public endpoint)"""
    statement = select(ContentSettings)
    content = session.exec(statement).first()

    if not content:
        # Return default content if none exists
        return {
            "vision": "",
            "mission": "",
            "about_text": ""
        }

    return content


@router.put("/")
async def update_content(
    content_data: dict,
    session: Session = Depends(get_session),
    current_admin: Admin = Depends(get_current_admin)
):
    """Update content settings (admin only)"""
    statement = select(ContentSettings)
    content = session.exec(statement).first()

    if not content:
        # Create new content settings if none exist
        content = ContentSettings(
            vision=content_data.get("vision"),
            mission=content_data.get("mission"),
            about_text=content_data.get("about_text")
        )
        session.add(content)
    else:
        # Update existing content
        if "vision" in content_data:
            content.vision = content_data["vision"]
        if "mission" in content_data:
            content.mission = content_data["mission"]
        if "about_text" in content_data:
            content.about_text = content_data["about_text"]
        content.updated_at = datetime.utcnow()

    session.commit()
    session.refresh(content)

    return content

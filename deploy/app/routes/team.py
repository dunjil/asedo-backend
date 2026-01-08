from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from typing import List
from app.database import get_session
from app.models.team import TeamMember
from app.models.admin import Admin
from app.utils.auth import get_current_admin
from datetime import datetime

router = APIRouter(prefix="/api/team", tags=["Team"])


@router.get("/", response_model=List[TeamMember])
async def get_team_members(
    published_only: bool = True,
    session: Session = Depends(get_session)
):
    """Get all team members (public endpoint - returns only published by default)"""
    statement = select(TeamMember)

    if published_only:
        statement = statement.where(TeamMember.published == True)

    statement = statement.order_by(TeamMember.order.asc(), TeamMember.created_at.desc())
    members = session.exec(statement).all()

    return members


@router.get("/{member_id}", response_model=TeamMember)
async def get_team_member(member_id: int, session: Session = Depends(get_session)):
    """Get a single team member by ID (public endpoint)"""
    statement = select(TeamMember).where(TeamMember.id == member_id)
    member = session.exec(statement).first()

    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team member not found"
        )

    return member


@router.post("/", response_model=TeamMember, status_code=status.HTTP_201_CREATED)
async def create_team_member(
    member_data: TeamMember,
    session: Session = Depends(get_session),
    current_admin: Admin = Depends(get_current_admin)
):
    """Create a new team member (admin only)"""
    # Create new team member
    new_member = TeamMember(**member_data.model_dump(exclude={"id", "created_at", "updated_at"}))

    session.add(new_member)
    session.commit()
    session.refresh(new_member)

    return new_member


@router.put("/{member_id}", response_model=TeamMember)
async def update_team_member(
    member_id: int,
    member_data: dict,
    session: Session = Depends(get_session),
    current_admin: Admin = Depends(get_current_admin)
):
    """Update a team member (admin only)"""
    statement = select(TeamMember).where(TeamMember.id == member_id)
    member = session.exec(statement).first()

    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team member not found"
        )

    # Update fields - explicitly handle all fields including image_url
    for key, value in member_data.items():
        if key not in ["id", "created_at"] and hasattr(member, key):
            setattr(member, key, value)

    # Always update the timestamp
    member.updated_at = datetime.utcnow()

    session.add(member)  # Explicitly mark as modified
    session.commit()
    session.refresh(member)

    return member


@router.delete("/{member_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_team_member(
    member_id: int,
    session: Session = Depends(get_session),
    current_admin: Admin = Depends(get_current_admin)
):
    """Delete a team member (admin only)"""
    statement = select(TeamMember).where(TeamMember.id == member_id)
    member = session.exec(statement).first()

    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team member not found"
        )

    session.delete(member)
    session.commit()

    return None

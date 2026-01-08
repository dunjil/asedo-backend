from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from typing import List
from app.database import get_session
from app.models.project import Project
from app.models.admin import Admin
from app.utils.auth import get_current_admin
from datetime import datetime

router = APIRouter(prefix="/api/projects", tags=["Projects"])


@router.get("/", response_model=List[Project])
async def get_projects(
    skip: int = 0,
    limit: int = 100,
    session: Session = Depends(get_session)
):
    """Get all projects (public endpoint)"""
    statement = select(Project).offset(skip).limit(limit).order_by(Project.display_order.asc(), Project.created_at.desc())
    projects = session.exec(statement).all()

    return projects


@router.get("/{slug}", response_model=Project)
async def get_project(slug: str, session: Session = Depends(get_session)):
    """Get a single project by slug (public endpoint)"""
    statement = select(Project).where(Project.slug == slug)
    project = session.exec(statement).first()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    return project


@router.post("/", response_model=Project, status_code=status.HTTP_201_CREATED)
async def create_project(
    project_data: Project,
    session: Session = Depends(get_session),
    current_admin: Admin = Depends(get_current_admin)
):
    """Create a new project (admin only)"""
    # Check if slug already exists
    statement = select(Project).where(Project.slug == project_data.slug)
    existing_project = session.exec(statement).first()

    if existing_project:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A project with this slug already exists"
        )

    # Create new project
    new_project = Project(**project_data.model_dump(exclude={"id", "created_at", "updated_at"}))

    session.add(new_project)
    session.commit()
    session.refresh(new_project)

    return new_project


@router.put("/{project_id}", response_model=Project)
async def update_project(
    project_id: int,
    project_data: dict,
    session: Session = Depends(get_session),
    current_admin: Admin = Depends(get_current_admin)
):
    """Update a project (admin only)"""
    statement = select(Project).where(Project.id == project_id)
    project = session.exec(statement).first()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    # Update fields - explicitly handle all fields including image_url and images array
    for key, value in project_data.items():
        if key not in ["id", "created_at"] and hasattr(project, key):
            setattr(project, key, value)

    # Always update the timestamp
    project.updated_at = datetime.utcnow()

    session.add(project)  # Explicitly mark as modified
    session.commit()
    session.refresh(project)

    return project


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(
    project_id: int,
    session: Session = Depends(get_session),
    current_admin: Admin = Depends(get_current_admin)
):
    """Delete a project (admin only)"""
    statement = select(Project).where(Project.id == project_id)
    project = session.exec(statement).first()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    session.delete(project)
    session.commit()

    return None

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel import Session, select
from typing import List, Optional
from datetime import datetime

from app.database import get_session
from app.models.service import Service
from app.schemas.service import ServiceCreate, ServiceUpdate, ServiceResponse
from app.utils.auth import get_current_admin
from app.models.admin import Admin

router = APIRouter(tags=["Services"])

# ============================================================================
# PUBLIC ENDPOINTS (No Authentication Required)
# ============================================================================

@router.get("/", response_model=List[ServiceResponse])
async def get_services(
    published: bool = Query(True, description="Filter by published status"),
    session: Session = Depends(get_session)
):
    """
    Get all services, optionally filtered by published status.
    """
    statement = select(Service)

    if published:
        statement = statement.where(Service.published == True)

    statement = statement.order_by(Service.order.asc())
    services = session.exec(statement).all()

    return services


@router.get("/{slug}", response_model=ServiceResponse)
async def get_service_by_slug(
    slug: str,
    session: Session = Depends(get_session)
):
    """
    Get a single service by slug.
    """
    statement = select(Service).where(Service.slug == slug)
    service = session.exec(statement).first()

    if not service:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Service with slug '{slug}' not found"
        )

    return service


# ============================================================================
# PROTECTED ENDPOINTS (Admin Authentication Required)
# ============================================================================

@router.post("/", response_model=ServiceResponse, status_code=status.HTTP_201_CREATED)
async def create_service(
    service_data: ServiceCreate,
    session: Session = Depends(get_session),
    current_admin: Admin = Depends(get_current_admin)
):
    """
    Create a new service. Requires admin authentication.
    """
    # Check if slug already exists
    existing = session.exec(
        select(Service).where(Service.slug == service_data.slug)
    ).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Service with slug '{service_data.slug}' already exists"
        )

    # Create new service
    new_service = Service(**service_data.model_dump(exclude_unset=True))

    session.add(new_service)
    session.commit()
    session.refresh(new_service)

    return new_service


@router.put("/{service_id}", response_model=ServiceResponse)
async def update_service(
    service_id: int,
    service_data: ServiceUpdate,
    session: Session = Depends(get_session),
    current_admin: Admin = Depends(get_current_admin)
):
    """
    Update an existing service. Requires admin authentication.
    """
    # Find existing service
    service = session.get(Service, service_id)

    if not service:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Service with id {service_id} not found"
        )

    # Check slug uniqueness if slug is being updated
    if service_data.slug and service_data.slug != service.slug:
        existing = session.exec(
            select(Service).where(Service.slug == service_data.slug)
        ).first()

        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Service with slug '{service_data.slug}' already exists"
            )

    # Update fields
    update_data = service_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(service, key, value)

    service.updated_at = datetime.utcnow()

    session.add(service)
    session.commit()
    session.refresh(service)

    return service


@router.delete("/{service_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_service(
    service_id: int,
    session: Session = Depends(get_session),
    current_admin: Admin = Depends(get_current_admin)
):
    """
    Delete a service and its associated image file. Requires admin authentication.
    """
    from pathlib import Path
    from app.config import settings

    service = session.get(Service, service_id)

    if not service:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Service with id {service_id} not found"
        )

    # Delete associated image file if it exists
    if service.image:
        # Handle both absolute paths and relative paths
        if service.image.startswith('/uploads/'):
            image_path = Path(settings.upload_dir) / service.image.replace('/uploads/', '')
        elif service.image.startswith('uploads/'):
            image_path = Path(service.image)
        else:
            image_path = Path(settings.upload_dir) / service.image

        if image_path.exists() and image_path.is_file():
            try:
                image_path.unlink()
            except Exception as e:
                # Log the error but don't fail the deletion
                print(f"Warning: Could not delete image file {image_path}: {e}")

    session.delete(service)
    session.commit()

    return None

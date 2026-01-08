from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from typing import List, Optional
from app.database import get_session
from app.models.blog import BlogPost
from app.models.admin import Admin
from app.utils.auth import get_current_admin
from datetime import datetime

router = APIRouter(prefix="/api/blog", tags=["Blog"])


@router.get("/", response_model=List[BlogPost])
async def get_blog_posts(
    published_only: bool = True,
    skip: int = 0,
    limit: int = 100,
    session: Session = Depends(get_session)
):
    """Get all blog posts (public endpoint - returns only published by default)"""
    statement = select(BlogPost)

    if published_only:
        statement = statement.where(BlogPost.published == True)

    statement = statement.offset(skip).limit(limit).order_by(BlogPost.created_at.desc())
    posts = session.exec(statement).all()

    return posts


@router.get("/{slug}", response_model=BlogPost)
async def get_blog_post(slug: str, session: Session = Depends(get_session)):
    """Get a single blog post by slug (public endpoint)"""
    statement = select(BlogPost).where(BlogPost.slug == slug)
    post = session.exec(statement).first()

    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Blog post not found"
        )

    return post


@router.post("/", response_model=BlogPost, status_code=status.HTTP_201_CREATED)
async def create_blog_post(
    post_data: BlogPost,
    session: Session = Depends(get_session),
    current_admin: Admin = Depends(get_current_admin)
):
    """Create a new blog post (admin only)"""
    # Check if slug already exists
    statement = select(BlogPost).where(BlogPost.slug == post_data.slug)
    existing_post = session.exec(statement).first()

    if existing_post:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A blog post with this slug already exists"
        )

    # Create new post
    new_post = BlogPost(**post_data.model_dump(exclude={"id", "created_at", "updated_at"}))
    new_post.author = current_admin.username

    session.add(new_post)
    session.commit()
    session.refresh(new_post)

    return new_post


@router.put("/{post_id}", response_model=BlogPost)
async def update_blog_post(
    post_id: int,
    post_data: dict,
    session: Session = Depends(get_session),
    current_admin: Admin = Depends(get_current_admin)
):
    """Update a blog post (admin only)"""
    statement = select(BlogPost).where(BlogPost.id == post_id)
    post = session.exec(statement).first()

    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Blog post not found"
        )

    # Update fields - explicitly handle all fields including image_url and created_at
    for key, value in post_data.items():
        if key not in ["id"] and hasattr(post, key):
            # Handle datetime fields specially
            if key == "created_at" and isinstance(value, str):
                setattr(post, key, datetime.fromisoformat(value.replace('Z', '+00:00')))
            else:
                setattr(post, key, value)

    # Always update the timestamp
    post.updated_at = datetime.utcnow()

    session.add(post)  # Explicitly mark as modified
    session.commit()
    session.refresh(post)

    return post


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_blog_post(
    post_id: int,
    session: Session = Depends(get_session),
    current_admin: Admin = Depends(get_current_admin)
):
    """Delete a blog post (admin only)"""
    statement = select(BlogPost).where(BlogPost.id == post_id)
    post = session.exec(statement).first()

    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Blog post not found"
        )

    session.delete(post)
    session.commit()

    return None

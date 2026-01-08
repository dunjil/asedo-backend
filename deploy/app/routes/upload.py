from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from pathlib import Path
from typing import List
import shutil
import uuid
from datetime import datetime
from PIL import Image
import io
from app.config import settings
from app.models.admin import Admin
from app.utils.auth import get_current_admin

router = APIRouter(prefix="/api/upload", tags=["Upload"])


def get_file_extension(filename: str) -> str:
    """Extract file extension from filename"""
    return Path(filename).suffix.lower()


def generate_unique_filename(original_filename: str, force_webp: bool = True) -> str:
    """Generate a unique filename using UUID"""
    if force_webp:
        ext = ".webp"
    else:
        ext = get_file_extension(original_filename)
    unique_name = f"{uuid.uuid4()}{ext}"
    return unique_name


def convert_to_webp(file_content: bytes, quality: int = 85) -> bytes:
    """Convert an image to WebP format"""
    try:
        # Open the image
        image = Image.open(io.BytesIO(file_content))

        # Convert RGBA to RGB if necessary (WebP supports both, but RGB is more efficient)
        if image.mode in ('RGBA', 'LA', 'P'):
            # Create a white background
            background = Image.new('RGB', image.size, (255, 255, 255))
            if image.mode == 'P':
                image = image.convert('RGBA')
            background.paste(image, mask=image.split()[-1] if image.mode in ('RGBA', 'LA') else None)
            image = background
        elif image.mode != 'RGB':
            image = image.convert('RGB')

        # Save as WebP
        output = io.BytesIO()
        image.save(output, format='WEBP', quality=quality, method=6)
        output.seek(0)
        return output.read()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to process image: {str(e)}"
        )


@router.post("/image")
async def upload_image(
    file: UploadFile = File(...),
    current_admin: Admin = Depends(get_current_admin)
):
    """Upload an image (admin only)"""

    # Validate file extension
    file_ext = get_file_extension(file.filename)
    if file_ext not in settings.allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type not allowed. Allowed types: {', '.join(settings.allowed_extensions)}"
        )

    # Read file content
    file_content = await file.read()
    file_size = len(file_content)

    if file_size > settings.max_upload_size:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File too large. Maximum size: {settings.max_upload_size / (1024 * 1024)}MB"
        )

    # Convert to WebP
    webp_content = convert_to_webp(file_content)
    webp_size = len(webp_content)

    # Create upload directory structure: uploads/YYYY/MM/
    now = datetime.now()
    year_month_dir = Path(settings.upload_dir) / str(now.year) / f"{now.month:02d}"
    year_month_dir.mkdir(parents=True, exist_ok=True)

    # Generate unique filename with .webp extension
    unique_filename = generate_unique_filename(file.filename, force_webp=True)
    file_path = year_month_dir / unique_filename

    # Save WebP file
    try:
        with open(file_path, "wb") as buffer:
            buffer.write(webp_content)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save file: {str(e)}"
        )

    # Return the URL path (relative to frontend public directory)
    file_url = f"/uploads/{now.year}/{now.month:02d}/{unique_filename}"

    return {
        "filename": unique_filename,
        "url": file_url,
        "size": webp_size,
        "original_size": file_size
    }


@router.post("/images")
async def upload_multiple_images(
    files: List[UploadFile] = File(...),
    current_admin: Admin = Depends(get_current_admin)
):
    """Upload multiple images (admin only) - max 20 images"""

    # Limit to 20 images
    if len(files) > 20:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Maximum 20 images allowed per upload"
        )

    uploaded_files = []
    errors = []

    for file in files:
        try:
            # Validate file extension
            file_ext = get_file_extension(file.filename)
            if file_ext not in settings.allowed_extensions:
                errors.append({
                    "filename": file.filename,
                    "error": f"File type not allowed. Allowed types: {', '.join(settings.allowed_extensions)}"
                })
                continue

            # Read file content
            file_content = await file.read()
            file_size = len(file_content)

            if file_size > settings.max_upload_size:
                errors.append({
                    "filename": file.filename,
                    "error": f"File too large. Maximum size: {settings.max_upload_size / (1024 * 1024)}MB"
                })
                continue

            # Convert to WebP
            webp_content = convert_to_webp(file_content)
            webp_size = len(webp_content)

            # Create upload directory structure: uploads/YYYY/MM/
            now = datetime.now()
            year_month_dir = Path(settings.upload_dir) / str(now.year) / f"{now.month:02d}"
            year_month_dir.mkdir(parents=True, exist_ok=True)

            # Generate unique filename with .webp extension
            unique_filename = generate_unique_filename(file.filename, force_webp=True)
            file_path = year_month_dir / unique_filename

            # Save WebP file
            with open(file_path, "wb") as buffer:
                buffer.write(webp_content)

            # Return the URL path
            file_url = f"/uploads/{now.year}/{now.month:02d}/{unique_filename}"

            uploaded_files.append({
                "filename": unique_filename,
                "original_filename": file.filename,
                "url": file_url,
                "size": webp_size,
                "original_size": file_size
            })

        except Exception as e:
            errors.append({
                "filename": file.filename,
                "error": str(e)
            })

    return {
        "uploaded": uploaded_files,
        "errors": errors,
        "total": len(uploaded_files),
        "failed": len(errors)
    }

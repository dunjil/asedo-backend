from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from app.database import get_session
from app.models.admin import Admin
from app.schemas.auth import LoginRequest, TokenResponse, RefreshTokenRequest, AdminCreate, AdminResponse
from app.utils.security import verify_password, get_password_hash
from app.utils.auth import create_access_token, create_refresh_token, verify_token

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/login", response_model=TokenResponse)
async def login(login_data: LoginRequest, session: Session = Depends(get_session)):
    """Admin login endpoint"""
    # Find admin by username
    statement = select(Admin).where(Admin.username == login_data.username)
    admin = session.exec(statement).first()

    if not admin or not verify_password(login_data.password, admin.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )

    if not admin.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin account is inactive"
        )

    # Create tokens (sub must be string for JWT standard compliance)
    access_token = create_access_token(data={"sub": str(admin.id)})
    refresh_token = create_refresh_token(data={"sub": str(admin.id)})

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_access_token(
    refresh_data: RefreshTokenRequest,
    session: Session = Depends(get_session)
):
    """Refresh access token using refresh token"""
    payload = verify_token(refresh_data.refresh_token, token_type="refresh")
    admin_id = payload.get("sub")

    if admin_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

    # Convert to int if it's a string
    if isinstance(admin_id, str):
        admin_id = int(admin_id)

    # Verify admin still exists and is active
    statement = select(Admin).where(Admin.id == admin_id)
    admin = session.exec(statement).first()

    if not admin or not admin.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Admin not found or inactive"
        )

    # Create new tokens (sub must be string for JWT standard compliance)
    access_token = create_access_token(data={"sub": str(admin.id)})
    new_refresh_token = create_refresh_token(data={"sub": str(admin.id)})

    return TokenResponse(
        access_token=access_token,
        refresh_token=new_refresh_token
    )


@router.post("/register", response_model=AdminResponse, status_code=status.HTTP_201_CREATED)
async def register_admin(admin_data: AdminCreate, session: Session = Depends(get_session)):
    """Register a new admin (you may want to protect this endpoint in production)"""
    # Check if username already exists
    statement = select(Admin).where(Admin.username == admin_data.username)
    existing_admin = session.exec(statement).first()
    if existing_admin:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )

    # Check if email already exists
    statement = select(Admin).where(Admin.email == admin_data.email)
    existing_email = session.exec(statement).first()
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Create new admin
    new_admin = Admin(
        username=admin_data.username,
        email=admin_data.email,
        password_hash=get_password_hash(admin_data.password)
    )

    session.add(new_admin)
    session.commit()
    session.refresh(new_admin)

    return new_admin

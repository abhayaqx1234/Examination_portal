from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from app.dependencies.database import get_db
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.auth import LoginRequest, Token, UserResponse
from app.utils.security import verify_password, create_access_token
from app.utils.rate_limiter import login_rate_limiter
from app.services.audit_service import log_audit

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=Token, summary="User login (Admin or Student)")
def login(login_data: LoginRequest, request: Request, db: Session = Depends(get_db)):
    """
    Authenticates a user via username or email and password.
    Returns a signed JWT bearer token and user profile metadata.
    Protected by rate limiting and recorded in audit log.
    """
    client_ip = request.client.host if request.client else "unknown"
    rate_key = f"{client_ip}:{login_data.username_or_email.strip()}"
    login_rate_limiter.check_rate_limit(rate_key)

    identifier = login_data.username_or_email.strip()
    user = db.query(User).filter(
        (User.username == identifier) | (User.email == identifier)
    ).first()

    if not user or not verify_password(login_data.password, user.hashed_password):
        log_audit(
            db,
            action="LOGIN_FAILED",
            target_type="user",
            details=f"Failed login attempt for identifier: {identifier}",
            ip_address=client_ip
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials: username/email or password incorrect.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        log_audit(
            db,
            action="LOGIN_INACTIVE_BLOCKED",
            user_id=user.id,
            target_type="user",
            target_id=user.id,
            details=f"Inactive account login blocked: {user.username}",
            ip_address=client_ip
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive. Please contact your administrator.",
        )

    # Build token payload
    token_payload = {
        "sub": str(user.id),
        "username": user.username,
        "email": user.email,
        "role": user.role
    }
    access_token = create_access_token(data=token_payload)

    full_name = None
    student_id = None
    if user.student_profile:
        full_name = user.student_profile.full_name
        student_id = user.student_profile.student_id

    log_audit(
        db,
        action="LOGIN_SUCCESS",
        user_id=user.id,
        target_type="user",
        target_id=user.id,
        details=f"Successful login for role: {user.role}",
        ip_address=client_ip
    )

    return Token(
        access_token=access_token,
        token_type="bearer",
        role=user.role,
        user_id=user.id,
        username=user.username,
        email=user.email,
        full_name=full_name,
        student_id=student_id
    )


@router.get("/me", response_model=UserResponse, summary="Get current logged in user")
def get_me(current_user: User = Depends(get_current_user)):
    """
    Returns profile information for the authenticated user.
    """
    full_name = None
    student_id = None
    if current_user.student_profile:
        full_name = current_user.student_profile.full_name
        student_id = current_user.student_profile.student_id

    return UserResponse(
        id=current_user.id,
        username=current_user.username,
        email=current_user.email,
        role=current_user.role,
        is_active=current_user.is_active,
        full_name=full_name,
        student_id=student_id
    )

"""Auth routes: login (JWT), GET /me (current user from token)."""
from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import CurrentUser
from app.core.database import get_db
from app.core.security import create_access_token, verify_password
from app.crud.user import get_user_by_email
from app.schemas.auth import LoginRequest, TokenResponse, UserResponse
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter()


@router.post("/login", response_model=TokenResponse)
async def login(
    body: LoginRequest,
    session: AsyncSession = Depends(get_db),
):
    """Login with email/password; return JWT and optional user info. Company from server only."""
    user = await get_user_by_email(session, body.email)
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    token = create_access_token(
        sub=user.id,
        company_id=user.company_id,
        email=user.email,
    )
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=UserResponse(
            id=user.id,
            email=user.email,
            role=user.role.value,
            company_id=user.company_id,
        ),
    )


@router.get("/me", response_model=UserResponse)
async def me(current_user: CurrentUser):
    """Return current user from JWT (company resolved server-side only)."""
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        role=current_user.role.value,
        company_id=current_user.company_id,
    )

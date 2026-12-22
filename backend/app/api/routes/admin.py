
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from app.core.security import (
    authenticate_admin,
    create_access_token,
    ACCESS_TOKEN_EXPIRE_MINUTES
)

router = APIRouter()


class AdminLoginRequest(BaseModel):
    username: str
    password: str


@router.post("/admin/login")
def admin_login(request: AdminLoginRequest):

    valid_admin = authenticate_admin(
        request.username,
        request.password
    )

    if not valid_admin:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect admin username or password."
        )

    access_token = create_access_token(request.username)

    return {
        "message": "Admin login successful.",
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in_minutes": ACCESS_TOKEN_EXPIRE_MINUTES
    }

import os

from fastapi import APIRouter, Depends, HTTPException, Request, status

from backend import auth as auth_service
from backend.auth_schemas import LoginRequest, LoginResponse, UserInfoResponse

router = APIRouter(prefix="/auth", tags=["auth"])


def _auth_error():
    # Generic message to avoid user enumeration.
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Identifiants invalides.",
    )


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest, request: Request):
    ip = auth_service.get_client_ip(request)
    auth_service.login_limiter.check(ip)

    user = auth_service.authenticate_user(payload.username.strip(), payload.password)
    if not user:
        auth_service.login_limiter.record_failure(ip)
        raise _auth_error()

    token = auth_service.create_access_token(user["id"])
    return LoginResponse(
        access_token=token,
        username=user["username"],
        is_admin=bool(user["is_admin"]),
    )


@router.get("/me", response_model=UserInfoResponse)
async def me(current_user: dict = Depends(auth_service.get_current_user)):
    return UserInfoResponse(username=current_user["username"], is_admin=current_user["is_admin"])

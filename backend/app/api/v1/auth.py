from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, Request, Response
from sqlmodel import Session, select

from app.api.deps import get_db
from app.core.config import get_settings
from app.core.exceptions import AppException
from app.core.responses import ApiSuccessResponse, success_response
from app.core.security import (
    audit,
    create_session,
    get_current_user,
    hash_password,
    login_limiter,
    new_token,
    revoke_sessions,
    token_hash,
    verify_password,
)
from app.models.auth import AuthSession, PasswordResetToken, Role, User
from app.schemas.auth import (
    ForgotPasswordRequest,
    LoginRequest,
    PasswordResetData,
    ResetPasswordRequest,
    SessionData,
    UserData,
)

settings = get_settings()
router = APIRouter(prefix="/auth", tags=["authentication"])


def _user_data(session: Session, user: User) -> UserData:
    roles = list(user.roles)
    permissions = sorted({permission.code for role in roles for permission in role.permissions})
    if any(role.name == "SUPER_ADMIN" for role in roles):
        permissions = sorted({item.code for item in session.exec(select(Role)).all() for item in item.permissions})
    return UserData(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        hospital_id=user.hospital_id,
        roles=[{"name": role.name} for role in roles],
        permissions=permissions,
    )


def _set_auth_cookies(response: Response, session_token: str, csrf_token: str) -> None:
    common = {
        "secure": settings.cookie_secure,
        "httponly": True,
        "samesite": settings.cookie_samesite,
        "path": "/",
    }
    response.set_cookie(settings.session_cookie_name, session_token, max_age=settings.session_ttl_minutes * 60, **common)
    response.set_cookie(
        settings.csrf_cookie_name,
        csrf_token,
        max_age=settings.session_ttl_minutes * 60,
        httponly=False,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
        path="/",
    )


@router.post("/login", response_model=ApiSuccessResponse[UserData])
def login(payload: LoginRequest, request: Request, response: Response, session: Session = Depends(get_db)) -> ApiSuccessResponse[UserData]:
    key = f"{request.client.host if request.client else 'unknown'}:{payload.email.lower()}"
    login_limiter.check(key)
    user = session.exec(select(User).where(User.email == payload.email.lower())).first()
    if not user or not user.is_active or not verify_password(payload.password, user.hashed_password):
        audit(session, request, "login_failed", details={"email": payload.email.lower()})
        raise AppException("Invalid email or password", code="INVALID_CREDENTIALS", status_code=401)
    session_token, csrf_token = create_session(session, request, user)
    _set_auth_cookies(response, session_token, csrf_token)
    audit(session, request, "login_succeeded", user.id)
    return success_response(_user_data(session, user), message="Login successful")


@router.post("/logout", response_model=ApiSuccessResponse[dict[str, bool]])
def logout(request: Request, response: Response, user: User = Depends(get_current_user), session: Session = Depends(get_db)) -> ApiSuccessResponse[dict[str, bool]]:
    raw_token = request.cookies.get(settings.session_cookie_name)
    auth_session = session.exec(select(AuthSession).where(AuthSession.token_hash == token_hash(raw_token or ""))).first()
    if auth_session:
        auth_session.revoked_at = datetime.now(UTC)
        session.add(auth_session)
        session.commit()
    audit(session, request, "logout", user.id)
    response.delete_cookie(settings.session_cookie_name, path="/")
    response.delete_cookie(settings.csrf_cookie_name, path="/")
    return success_response({"logged_out": True})


@router.post("/refresh", response_model=ApiSuccessResponse[SessionData])
def refresh(request: Request, response: Response, user: User = Depends(get_current_user), session: Session = Depends(get_db)) -> ApiSuccessResponse[SessionData]:
    raw_token = request.cookies.get(settings.session_cookie_name)
    old_session = session.exec(select(AuthSession).where(AuthSession.token_hash == token_hash(raw_token or ""))).first()
    if old_session:
        old_session.revoked_at = datetime.now(UTC)
        session.add(old_session)
        session.commit()
    session_token, csrf_token = create_session(session, request, user)
    _set_auth_cookies(response, session_token, csrf_token)
    expires_at = datetime.now(UTC) + timedelta(minutes=settings.session_ttl_minutes)
    return success_response(SessionData(expires_at=expires_at))


@router.get("/me", response_model=ApiSuccessResponse[UserData])
def current_user(user: User = Depends(get_current_user), session: Session = Depends(get_db)) -> ApiSuccessResponse[UserData]:
    return success_response(_user_data(session, user))


@router.post("/forgot-password", response_model=ApiSuccessResponse[PasswordResetData])
def forgot_password(payload: ForgotPasswordRequest, request: Request, session: Session = Depends(get_db)) -> ApiSuccessResponse[PasswordResetData]:
    key = f"password-reset:{request.client.host if request.client else 'unknown'}:{payload.email.lower()}"
    login_limiter.check(key, limit=5, window_minutes=15)
    user = session.exec(select(User).where(User.email == payload.email.lower())).first()
    data = PasswordResetData(accepted=True)
    if user and user.is_active:
        raw_token = new_token()
        session.add(PasswordResetToken(
            user_id=user.id,
            token_hash=token_hash(raw_token),
            expires_at=datetime.now(UTC) + timedelta(minutes=settings.password_reset_ttl_minutes),
        ))
        session.commit()
        if settings.environment == "development":
            data.development_token = raw_token
        audit(session, request, "password_reset_requested", user.id)
    return success_response(data, message="If the account exists, reset instructions have been sent")


@router.post("/reset-password", response_model=ApiSuccessResponse[dict[str, bool]])
def reset_password(payload: ResetPasswordRequest, request: Request, session: Session = Depends(get_db)) -> ApiSuccessResponse[dict[str, bool]]:
    reset = session.exec(select(PasswordResetToken).where(PasswordResetToken.token_hash == token_hash(payload.token))).first()
    now = datetime.now(UTC)
    if not reset or reset.used_at or reset.expires_at <= now:
        raise AppException("Invalid or expired reset token", code="INVALID_RESET_TOKEN", status_code=400)
    user = session.get(User, reset.user_id)
    if not user:
        raise AppException("Invalid or expired reset token", code="INVALID_RESET_TOKEN", status_code=400)
    user.hashed_password = hash_password(payload.password)
    reset.used_at = now
    session.add(user)
    session.add(reset)
    session.commit()
    revoke_sessions(session, user.id)
    audit(session, request, "password_reset_completed", user.id)
    return success_response({"password_reset": True})
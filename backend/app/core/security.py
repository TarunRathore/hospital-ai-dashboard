import hashlib
import secrets
from collections import defaultdict, deque
from datetime import UTC, datetime, timedelta
from uuid import UUID

from fastapi import Depends, Request
from passlib.context import CryptContext
from sqlmodel import Session, select

from app.api.deps import get_db
from app.core.config import get_settings
from app.core.exceptions import AppException
from app.models.auth import AuthSession, Permission, Role, RolePermission, User
from app.models.operations import AuditLog

settings = get_settings()
password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}
ROLE_NAMES = [
    "SUPER_ADMIN",
    "HOSPITAL_ADMIN",
    "DOCTOR",
    "NURSE",
    "RECEPTIONIST",
    "LAB_TECHNICIAN",
    "PHARMACIST",
    "ACCOUNTANT",
    "REPORT_ANALYST",
]
DEFAULT_PERMISSIONS = [
    "patients.read", "patients.create", "patients.update", "patients.delete",
    "reports.read", "reports.create", "reports.export", "ai.use", "ai.generate_report",
    "billing.read", "billing.create",
]
ROLE_PERMISSIONS = {
    "SUPER_ADMIN": DEFAULT_PERMISSIONS,
    "HOSPITAL_ADMIN": DEFAULT_PERMISSIONS,
    "DOCTOR": ["patients.read", "patients.update", "reports.read", "reports.create", "ai.use", "ai.generate_report"],
    "NURSE": ["patients.read", "patients.update", "reports.read", "ai.use"],
    "RECEPTIONIST": ["patients.read", "patients.create", "patients.update", "billing.read", "billing.create"],
    "LAB_TECHNICIAN": ["patients.read", "reports.read", "reports.create"],
    "PHARMACIST": ["patients.read", "billing.read"],
    "ACCOUNTANT": ["billing.read", "billing.create", "reports.read", "reports.export"],
    "REPORT_ANALYST": ["reports.read", "reports.create", "reports.export"],
}


class LoginRateLimiter:
    def __init__(self) -> None:
        self._attempts: dict[str, deque[datetime]] = defaultdict(deque)

    def check(self, key: str, limit: int = 10, window_minutes: int = 15) -> None:
        now = datetime.now(UTC)
        window = now - timedelta(minutes=window_minutes)
        attempts = self._attempts[key]
        while attempts and attempts[0] < window:
            attempts.popleft()
        if len(attempts) >= limit:
            raise AppException("Too many authentication attempts", code="RATE_LIMITED", status_code=429)
        attempts.append(now)


login_limiter = LoginRateLimiter()


def hash_password(password: str) -> str:
    return password_context.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    return password_context.verify(password, hashed_password)


def new_token() -> str:
    return secrets.token_urlsafe(32)


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def audit(session: Session, request: Request, action: str, user_id: UUID | None = None, details: dict | None = None) -> None:
    session.add(AuditLog(
        user_id=user_id,
        action=action,
        entity_type="authentication",
        details=details,
        ip_address=request.client.host if request.client else None,
    ))
    session.commit()


def create_session(session: Session, request: Request, user: User) -> tuple[str, str]:
    raw_token = new_token()
    csrf_token = new_token()
    session.add(AuthSession(
        user_id=user.id,
        token_hash=token_hash(raw_token),
        expires_at=datetime.now(UTC) + timedelta(minutes=settings.session_ttl_minutes),
        user_agent=request.headers.get("user-agent"),
        ip_address=request.client.host if request.client else None,
    ))
    session.commit()
    return raw_token, csrf_token


def get_current_user(request: Request, session: Session = Depends(get_db)) -> User:
    raw_token = request.cookies.get(settings.session_cookie_name)
    auth_session = session.exec(select(AuthSession).where(AuthSession.token_hash == token_hash(raw_token or ""))).first()
    now = datetime.now(UTC)
    if not auth_session or auth_session.revoked_at or auth_session.expires_at <= now:
        raise AppException("Authentication required", code="UNAUTHENTICATED", status_code=401)
    user = session.get(User, auth_session.user_id)
    if not user or not user.is_active:
        raise AppException("Authentication required", code="UNAUTHENTICATED", status_code=401)
    auth_session.last_seen_at = now
    session.add(auth_session)
    session.commit()
    if settings.csrf_enabled and request.method not in SAFE_METHODS:
        csrf_cookie = request.cookies.get(settings.csrf_cookie_name)
        csrf_header = request.headers.get("X-CSRF-Token")
        if not csrf_cookie or not csrf_header or not secrets.compare_digest(csrf_cookie, csrf_header):
            raise AppException("CSRF validation failed", code="CSRF_FAILED", status_code=403)
    return user


def require_permission(permission: str):
    def dependency(user: User = Depends(get_current_user), session: Session = Depends(get_db)) -> User:
        if any(role.name == "SUPER_ADMIN" for role in user.roles):
            return user
        role_ids = [role.id for role in user.roles]
        allowed = session.exec(
            select(Permission.code)
            .join(RolePermission)
            .where(RolePermission.role_id.in_(role_ids), Permission.code == permission)
        ).first()
        if not allowed:
            raise AppException("You do not have permission to perform this action", code="FORBIDDEN", status_code=403)
        return user
    return dependency


def require_role(*role_names: str):
    def dependency(user: User = Depends(get_current_user)) -> User:
        if not any(role.name in role_names for role in user.roles):
            raise AppException("You do not have the required role", code="FORBIDDEN", status_code=403)
        return user
    return dependency


def seed_auth_data(session: Session) -> None:
    permissions = {item.code: item for item in session.exec(select(Permission)).all()}
    for code in DEFAULT_PERMISSIONS:
        if code not in permissions:
            item = Permission(code=code, name=code.replace(".", " ").title())
            session.add(item)
            permissions[code] = item
    session.commit()
    roles = {item.name: item for item in session.exec(select(Role)).all()}
    for name in ROLE_NAMES:
        role = roles.get(name)
        if not role:
            role = Role(name=name)
            session.add(role)
            session.commit()
            roles[name] = role
        existing = {permission.code for permission in role.permissions}
        for code in ROLE_PERMISSIONS[name]:
            if code not in existing:
                role.permissions.append(permissions[code])
        session.add(role)
    session.commit()
    if settings.environment == "development" and settings.bootstrap_admin_email and settings.bootstrap_admin_password:
        user = session.exec(select(User).where(User.email == settings.bootstrap_admin_email.lower())).first()
        if not user:
            user = User(
                email=settings.bootstrap_admin_email.lower(),
                hashed_password=hash_password(settings.bootstrap_admin_password),
                full_name="Local Development Administrator",
                roles=[roles["SUPER_ADMIN"]],
            )
            session.add(user)
            session.commit()
        elif not verify_password(settings.bootstrap_admin_password, user.hashed_password):
            user.hashed_password = hash_password(settings.bootstrap_admin_password)
            user.is_active = True
            session.add(user)
            session.commit()


def revoke_sessions(session: Session, user_id: UUID) -> None:
    for item in session.exec(select(AuthSession).where(AuthSession.user_id == user_id, AuthSession.revoked_at.is_(None))).all():
        item.revoked_at = datetime.now(UTC)
        session.add(item)
    session.commit()
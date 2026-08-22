from datetime import UTC, datetime
from uuid import UUID

from sqlmodel import Field, Relationship, SQLModel

from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin


class RolePermission(SQLModel, table=True):
    __tablename__ = "role_permissions"

    role_id: UUID = Field(foreign_key="roles.id", primary_key=True, index=True)
    permission_id: UUID = Field(foreign_key="permissions.id", primary_key=True, index=True)


class UserRole(SQLModel, table=True):
    __tablename__ = "user_roles"

    user_id: UUID = Field(foreign_key="users.id", primary_key=True, index=True)
    role_id: UUID = Field(foreign_key="roles.id", primary_key=True, index=True)


class Permission(UUIDPrimaryKeyMixin, TimestampMixin, table=True):
    __tablename__ = "permissions"

    code: str = Field(index=True, unique=True, max_length=100)
    name: str = Field(max_length=150)
    description: str | None = Field(default=None, max_length=500)

    roles: list["Role"] = Relationship(back_populates="permissions", link_model=RolePermission)


class Role(UUIDPrimaryKeyMixin, TimestampMixin, table=True):
    __tablename__ = "roles"

    name: str = Field(index=True, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    hospital_id: UUID | None = Field(default=None, foreign_key="hospitals.id", index=True)

    users: list["User"] = Relationship(back_populates="roles", link_model=UserRole)
    permissions: list[Permission] = Relationship(
        back_populates="roles",
        link_model=RolePermission,
    )


class User(UUIDPrimaryKeyMixin, TimestampMixin, table=True):
    __tablename__ = "users"

    email: str = Field(index=True, unique=True, max_length=255)
    hashed_password: str = Field(max_length=255)
    full_name: str = Field(max_length=200)
    is_active: bool = Field(default=True, index=True)
    hospital_id: UUID | None = Field(default=None, foreign_key="hospitals.id", index=True)

    roles: list[Role] = Relationship(back_populates="users", link_model=UserRole)
    audit_logs: list["AuditLog"] = Relationship(back_populates="user")
    notifications: list["Notification"] = Relationship(back_populates="user")


class AuthSession(UUIDPrimaryKeyMixin, TimestampMixin, table=True):
    __tablename__ = "auth_sessions"

    user_id: UUID = Field(foreign_key="users.id", index=True)
    token_hash: str = Field(index=True, unique=True, max_length=64)
    expires_at: datetime = Field(index=True)
    last_seen_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    revoked_at: datetime | None = Field(default=None, index=True)
    user_agent: str | None = Field(default=None, max_length=500)
    ip_address: str | None = Field(default=None, max_length=45)


class PasswordResetToken(UUIDPrimaryKeyMixin, TimestampMixin, table=True):
    __tablename__ = "password_reset_tokens"

    user_id: UUID = Field(foreign_key="users.id", index=True)
    token_hash: str = Field(index=True, unique=True, max_length=64)
    expires_at: datetime = Field(index=True)
    used_at: datetime | None = Field(default=None, index=True)

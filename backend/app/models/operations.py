from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from sqlalchemy import Column
from sqlalchemy.dialects.postgresql import JSONB
from sqlmodel import Field, Relationship

from app.models.auth import User
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin
from app.models.clinical import Admission, Patient


class BillingRecord(UUIDPrimaryKeyMixin, TimestampMixin, table=True):
    __tablename__ = "billing_records"

    patient_id: UUID = Field(foreign_key="patients.id", index=True)
    hospital_id: UUID = Field(foreign_key="hospitals.id", index=True)
    admission_id: UUID | None = Field(default=None, foreign_key="admissions.id", index=True)
    amount: Decimal = Field(default=Decimal("0.00"), max_digits=12, decimal_places=2)
    status: str = Field(default="pending", index=True, max_length=50)
    billed_at: datetime = Field(index=True)
    paid_at: datetime | None = Field(default=None, index=True)

    patient: Patient | None = Relationship(back_populates="billing_records")
    admission: Admission | None = Relationship(back_populates="billing_records")


class Report(UUIDPrimaryKeyMixin, TimestampMixin, table=True):
    __tablename__ = "reports"

    hospital_id: UUID = Field(foreign_key="hospitals.id", index=True)
    type: str = Field(index=True, max_length=100)
    title: str = Field(max_length=255)
    status: str = Field(default="queued", index=True, max_length=50)
    requested_by_id: UUID | None = Field(default=None, foreign_key="users.id", index=True)
    parameters: dict[str, Any] | None = Field(default=None, sa_column=Column(JSONB))
    result_path: str | None = Field(default=None, max_length=500)


class Notification(UUIDPrimaryKeyMixin, TimestampMixin, table=True):
    __tablename__ = "notifications"

    user_id: UUID = Field(foreign_key="users.id", index=True)
    title: str = Field(max_length=200)
    message: str = Field(max_length=2000)
    type: str = Field(default="info", index=True, max_length=50)
    is_read: bool = Field(default=False, index=True)

    user: User | None = Relationship(back_populates="notifications")


class AuditLog(UUIDPrimaryKeyMixin, TimestampMixin, table=True):
    __tablename__ = "audit_logs"

    user_id: UUID | None = Field(default=None, foreign_key="users.id", index=True)
    action: str = Field(index=True, max_length=100)
    entity_type: str = Field(index=True, max_length=100)
    entity_id: UUID | None = Field(default=None, index=True)
    details: dict[str, Any] | None = Field(default=None, sa_column=Column(JSONB))
    ip_address: str | None = Field(default=None, max_length=45)

    user: User | None = Relationship(back_populates="audit_logs")


class KnowledgeDocument(UUIDPrimaryKeyMixin, TimestampMixin, table=True):
    """RAG-ready document store. Embedding column uses pgvector when extension is enabled."""

    __tablename__ = "knowledge_documents"

    hospital_id: UUID = Field(foreign_key="hospitals.id", index=True)
    title: str = Field(max_length=255)
    content: str
    source_type: str = Field(default="manual", index=True, max_length=50)
    metadata_json: dict[str, Any] | None = Field(default=None, sa_column=Column(JSONB))
    # Populated via migration once pgvector extension is confirmed available
    embedding_dimensions: int | None = Field(default=None)

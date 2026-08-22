from datetime import datetime
from uuid import UUID

from sqlmodel import Field, Relationship

from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin
from app.models.clinical import Patient
from app.models.hospital import Doctor


class LaboratoryOrder(UUIDPrimaryKeyMixin, TimestampMixin, table=True):
    __tablename__ = "laboratory_orders"

    patient_id: UUID = Field(foreign_key="patients.id", index=True)
    hospital_id: UUID = Field(foreign_key="hospitals.id", index=True)
    ordered_by_id: UUID | None = Field(default=None, foreign_key="doctors.id", index=True)
    status: str = Field(default="pending", index=True, max_length=50)
    ordered_at: datetime = Field(index=True)

    patient: Patient | None = Relationship(back_populates="laboratory_orders")
    results: list["LaboratoryResult"] = Relationship(back_populates="order")


class LaboratoryResult(UUIDPrimaryKeyMixin, TimestampMixin, table=True):
    __tablename__ = "laboratory_results"

    order_id: UUID = Field(foreign_key="laboratory_orders.id", index=True)
    test_name: str = Field(index=True, max_length=200)
    result_value: str | None = Field(default=None, max_length=500)
    unit: str | None = Field(default=None, max_length=50)
    reference_range: str | None = Field(default=None, max_length=100)
    status: str = Field(default="pending", index=True, max_length=50)
    resulted_at: datetime | None = Field(default=None, index=True)

    order: LaboratoryOrder | None = Relationship(back_populates="results")


class Medicine(UUIDPrimaryKeyMixin, TimestampMixin, table=True):
    __tablename__ = "medicines"

    hospital_id: UUID = Field(foreign_key="hospitals.id", index=True)
    name: str = Field(index=True, max_length=200)
    sku: str = Field(index=True, max_length=100)
    quantity_on_hand: int = Field(default=0, index=True)
    reorder_level: int = Field(default=10)
    unit: str = Field(default="unit", max_length=50)

    prescriptions: list["Prescription"] = Relationship(back_populates="medicine")


class Prescription(UUIDPrimaryKeyMixin, TimestampMixin, table=True):
    __tablename__ = "prescriptions"

    patient_id: UUID = Field(foreign_key="patients.id", index=True)
    doctor_id: UUID | None = Field(default=None, foreign_key="doctors.id", index=True)
    medicine_id: UUID = Field(foreign_key="medicines.id", index=True)
    dosage: str = Field(max_length=100)
    frequency: str = Field(max_length=100)
    duration_days: int = Field(default=1)
    status: str = Field(default="active", index=True, max_length=50)
    prescribed_at: datetime = Field(index=True)

    patient: Patient | None = Relationship(back_populates="prescriptions")
    doctor: Doctor | None = Relationship(back_populates="prescriptions")
    medicine: Medicine | None = Relationship(back_populates="prescriptions")

from datetime import date, datetime
from uuid import UUID

from sqlmodel import Field, Relationship

from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin
from app.models.hospital import Department, Doctor, Hospital


class Patient(UUIDPrimaryKeyMixin, TimestampMixin, table=True):
    __tablename__ = "patients"

    hospital_id: UUID = Field(foreign_key="hospitals.id", index=True)
    mrn: str = Field(index=True, max_length=50)
    first_name: str = Field(max_length=100)
    last_name: str = Field(max_length=100, index=True)
    date_of_birth: date | None = Field(default=None, index=True)
    gender: str | None = Field(default=None, max_length=20)
    phone: str | None = Field(default=None, max_length=30)
    email: str | None = Field(default=None, max_length=255)
    address: str | None = Field(default=None, max_length=500)

    hospital: Hospital | None = Relationship(back_populates="patients")
    appointments: list["Appointment"] = Relationship(back_populates="patient")
    admissions: list["Admission"] = Relationship(back_populates="patient")
    laboratory_orders: list["LaboratoryOrder"] = Relationship(back_populates="patient")
    prescriptions: list["Prescription"] = Relationship(back_populates="patient")
    billing_records: list["BillingRecord"] = Relationship(back_populates="patient")


class Appointment(UUIDPrimaryKeyMixin, TimestampMixin, table=True):
    __tablename__ = "appointments"

    patient_id: UUID = Field(foreign_key="patients.id", index=True)
    doctor_id: UUID | None = Field(default=None, foreign_key="doctors.id", index=True)
    department_id: UUID | None = Field(default=None, foreign_key="departments.id", index=True)
    hospital_id: UUID = Field(foreign_key="hospitals.id", index=True)
    scheduled_at: datetime = Field(index=True)
    status: str = Field(default="scheduled", index=True, max_length=50)
    notes: str | None = Field(default=None, max_length=1000)

    patient: Patient | None = Relationship(back_populates="appointments")
    doctor: Doctor | None = Relationship(back_populates="appointments")


class Bed(UUIDPrimaryKeyMixin, TimestampMixin, table=True):
    __tablename__ = "beds"

    hospital_id: UUID = Field(foreign_key="hospitals.id", index=True)
    department_id: UUID | None = Field(default=None, foreign_key="departments.id", index=True)
    bed_number: str = Field(index=True, max_length=50)
    bed_type: str = Field(default="standard", max_length=50)
    status: str = Field(default="available", index=True, max_length=50)

    hospital: Hospital | None = Relationship(back_populates="beds")
    department: Department | None = Relationship(back_populates="beds")
    admissions: list["Admission"] = Relationship(back_populates="bed")


class Admission(UUIDPrimaryKeyMixin, TimestampMixin, table=True):
    __tablename__ = "admissions"

    patient_id: UUID = Field(foreign_key="patients.id", index=True)
    hospital_id: UUID = Field(foreign_key="hospitals.id", index=True)
    department_id: UUID | None = Field(default=None, foreign_key="departments.id", index=True)
    bed_id: UUID | None = Field(default=None, foreign_key="beds.id", index=True)
    admitted_at: datetime = Field(index=True)
    discharged_at: datetime | None = Field(default=None, index=True)
    status: str = Field(default="active", index=True, max_length=50)
    reason: str | None = Field(default=None, max_length=500)

    patient: Patient | None = Relationship(back_populates="admissions")
    bed: Bed | None = Relationship(back_populates="admissions")
    billing_records: list["BillingRecord"] = Relationship(back_populates="admission")

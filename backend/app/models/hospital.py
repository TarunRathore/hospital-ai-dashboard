from uuid import UUID

from sqlmodel import Field, Relationship

from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin


class Hospital(UUIDPrimaryKeyMixin, TimestampMixin, table=True):
    __tablename__ = "hospitals"

    name: str = Field(index=True, max_length=200)
    code: str = Field(index=True, unique=True, max_length=50)
    address: str | None = Field(default=None, max_length=500)
    phone: str | None = Field(default=None, max_length=30)
    is_active: bool = Field(default=True, index=True)

    departments: list["Department"] = Relationship(back_populates="hospital")
    doctors: list["Doctor"] = Relationship(back_populates="hospital")
    patients: list["Patient"] = Relationship(back_populates="hospital")
    beds: list["Bed"] = Relationship(back_populates="hospital")


class Department(UUIDPrimaryKeyMixin, TimestampMixin, table=True):
    __tablename__ = "departments"

    hospital_id: UUID = Field(foreign_key="hospitals.id", index=True)
    name: str = Field(index=True, max_length=150)
    code: str = Field(index=True, max_length=50)
    is_active: bool = Field(default=True, index=True)

    hospital: Hospital | None = Relationship(back_populates="departments")
    doctors: list["Doctor"] = Relationship(back_populates="department")
    beds: list["Bed"] = Relationship(back_populates="department")


class Doctor(UUIDPrimaryKeyMixin, TimestampMixin, table=True):
    __tablename__ = "doctors"

    user_id: UUID | None = Field(default=None, foreign_key="users.id", index=True)
    hospital_id: UUID = Field(foreign_key="hospitals.id", index=True)
    department_id: UUID | None = Field(default=None, foreign_key="departments.id", index=True)
    license_number: str = Field(index=True, max_length=100)
    specialization: str | None = Field(default=None, max_length=150)
    is_active: bool = Field(default=True, index=True)

    hospital: Hospital | None = Relationship(back_populates="doctors")
    department: Department | None = Relationship(back_populates="doctors")
    appointments: list["Appointment"] = Relationship(back_populates="doctor")
    prescriptions: list["Prescription"] = Relationship(back_populates="doctor")

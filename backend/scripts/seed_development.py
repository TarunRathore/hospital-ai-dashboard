from datetime import UTC, datetime, timedelta
from decimal import Decimal

from sqlmodel import Session, select

from app.core.database import engine, init_db
from app.core.security import seed_auth_data
from app.models.clinical import Admission, Appointment, Bed, Patient
from app.models.hospital import Department, Hospital
from app.models.operations import BillingRecord
from app.models.pharmacy_lab import LaboratoryOrder


def seed() -> None:
    init_db()
    with Session(engine) as session:
        seed_auth_data(session)
        if session.exec(select(Hospital).where(Hospital.code == "DEV-CMC")).first():
            print("Development seed already exists (DEV-CMC); nothing to do.")
            return

        now = datetime.now(UTC).replace(minute=0, second=0, microsecond=0)
        hospital = Hospital(name="Central Medical Center [DEV SEED]", code="DEV-CMC", address="Development dataset")
        session.add(hospital)
        session.commit()
        departments = [
            Department(hospital_id=hospital.id, name="Emergency", code="ED"),
            Department(hospital_id=hospital.id, name="Cardiology", code="CARD"),
            Department(hospital_id=hospital.id, name="Pediatrics", code="PED"),
            Department(hospital_id=hospital.id, name="Radiology", code="RAD"),
        ]
        session.add_all(departments)
        session.commit()

        beds = []
        for department_index, department in enumerate(departments[:3]):
            for bed_index in range(1, 9):
                beds.append(Bed(
                    hospital_id=hospital.id,
                    department_id=department.id,
                    bed_number=f"{department.code}-{bed_index:02d}",
                    status="occupied" if (bed_index + department_index) % 3 else "available",
                ))
        session.add_all(beds)

        patients = []
        for index in range(1, 31):
            patients.append(Patient(
                hospital_id=hospital.id,
                mrn=f"DEV-{index:05d}",
                first_name=f"Sample{index}",
                last_name="Patient",
                created_at=now - timedelta(days=index % 28),
                updated_at=now - timedelta(days=index % 28),
            ))
        session.add_all(patients)
        session.commit()

        appointments = []
        admissions = []
        labs = []
        billing = []
        for index, patient in enumerate(patients):
            day = now - timedelta(days=index % 14)
            department = departments[index % len(departments)]
            appointments.append(Appointment(
                patient_id=patient.id, hospital_id=hospital.id, department_id=department.id,
                scheduled_at=day, status=["completed", "scheduled", "cancelled"][index % 3],
            ))
            if index < 18:
                admitted_at = day - timedelta(hours=4)
                discharged_at = day + timedelta(hours=8) if index % 4 == 0 else None
                admissions.append(Admission(
                    patient_id=patient.id, hospital_id=hospital.id, department_id=department.id,
                    bed_id=beds[index % len(beds)].id, admitted_at=admitted_at,
                    discharged_at=discharged_at, status="discharged" if discharged_at else "active",
                    reason="Emergency evaluation" if index % 5 == 0 else "Scheduled care",
                ))
            labs.append(LaboratoryOrder(
                patient_id=patient.id, hospital_id=hospital.id, ordered_at=day,
                status="pending" if index % 4 == 0 else "completed",
            ))
            billing.append(BillingRecord(
                patient_id=patient.id, hospital_id=hospital.id, amount=Decimal(150 + index * 25),
                status="paid", billed_at=day, paid_at=day,
            ))
        session.add_all(appointments + admissions + labs + billing)
        session.commit()
        print("Created development seed data: Central Medical Center [DEV SEED] (DEV-CMC), 30 patients, appointments, admissions, beds, labs, and billing records.")


if __name__ == "__main__":
    seed()
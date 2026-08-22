from collections import defaultdict
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from uuid import UUID

from sqlalchemy import func
from sqlmodel import Session, select

from app.models.clinical import Admission, Appointment, Bed, Patient
from app.models.hospital import Department, Hospital
from app.models.operations import BillingRecord
from app.models.pharmacy_lab import LaboratoryOrder
from app.schemas.dashboard import (
    DashboardFilters,
    DashboardInsight,
    DashboardSummary,
    DepartmentPerformance,
    OccupancyPoint,
    RevenuePoint,
    StatusPoint,
    TrendPoint,
)


def _bounds(filters: DashboardFilters) -> tuple[datetime, datetime]:
    return (
        datetime.combine(filters.start_date, time.min, tzinfo=UTC),
        datetime.combine(filters.end_date + timedelta(days=1), time.min, tzinfo=UTC),
    )


def _department_clause(column, department_id: UUID | None):
    return column == department_id if department_id else None


def _count(session: Session, statement) -> int:
    return int(session.exec(statement).one() or 0)


def _sum(session: Session, statement) -> Decimal:
    return session.exec(statement).one() or Decimal("0.00")


def summary(session: Session, filters: DashboardFilters) -> DashboardSummary:
    start, end = _bounds(filters)
    department = _department_clause(Appointment.department_id, filters.department_id)
    patient_department = _department_clause(Admission.department_id, filters.department_id)
    patients = select(func.count(Patient.id)).where(Patient.created_at >= start, Patient.created_at < end)
    appointments = select(func.count(Appointment.id)).where(Appointment.scheduled_at >= start, Appointment.scheduled_at < end)
    admissions = select(func.count(Admission.id)).where(Admission.admitted_at >= start, Admission.admitted_at < end)
    discharges = select(func.count(Admission.id)).where(Admission.discharged_at >= start, Admission.discharged_at < end)
    emergency = select(func.count(Admission.id)).where(
        Admission.admitted_at >= start, Admission.admitted_at < end,
        func.lower(Admission.reason).contains("emergency"),
    )
    pending_labs = select(func.count(LaboratoryOrder.id)).where(
        LaboratoryOrder.ordered_at >= start, LaboratoryOrder.ordered_at < end,
        LaboratoryOrder.status.in_(["pending", "processing"]),
    )
    revenue = select(func.coalesce(func.sum(BillingRecord.amount), 0)).where(
        BillingRecord.billed_at >= start, BillingRecord.billed_at < end,
    )
    if department is not None:
        appointments = appointments.where(department)
    if patient_department is not None:
        admissions = admissions.where(patient_department)
        discharges = discharges.where(patient_department)
        emergency = emergency.where(patient_department)
    total_beds = _count(session, select(func.count(Bed.id)))
    occupied_beds = _count(session, select(func.count(Bed.id)).where(func.lower(Bed.status).in_(["occupied", "in_use"])))
    occupancy = round((occupied_beds / total_beds) * 100, 1) if total_beds else 0
    return DashboardSummary(
        total_patients=_count(session, patients),
        today_appointments=_count(session, appointments),
        admissions=_count(session, admissions),
        discharges=_count(session, discharges),
        bed_occupancy=occupancy,
        emergency_cases=_count(session, emergency),
        pending_laboratory_reports=_count(session, pending_labs),
        today_revenue=_sum(session, revenue),
        seeded_data=session.exec(select(func.count(Hospital.id)).where(Hospital.code == "DEV-CMC")).one() > 0,
    )


def trends(session: Session, filters: DashboardFilters) -> list[TrendPoint]:
    start, end = _bounds(filters)
    visit_query = select(func.date_trunc("day", Appointment.scheduled_at), func.count(Appointment.id)).where(Appointment.scheduled_at >= start, Appointment.scheduled_at < end).group_by(func.date_trunc("day", Appointment.scheduled_at))
    admission_query = select(func.date_trunc("day", Admission.admitted_at), func.count(Admission.id)).where(Admission.admitted_at >= start, Admission.admitted_at < end).group_by(func.date_trunc("day", Admission.admitted_at))
    discharge_query = select(func.date_trunc("day", Admission.discharged_at), func.count(Admission.id)).where(Admission.discharged_at >= start, Admission.discharged_at < end).group_by(func.date_trunc("day", Admission.discharged_at))
    revenue_query = select(func.date_trunc("day", BillingRecord.billed_at), func.coalesce(func.sum(BillingRecord.amount), 0)).where(BillingRecord.billed_at >= start, BillingRecord.billed_at < end).group_by(func.date_trunc("day", BillingRecord.billed_at))
    if filters.department_id:
        visit_query = visit_query.where(Appointment.department_id == filters.department_id)
        admission_query = admission_query.where(Admission.department_id == filters.department_id)
        discharge_query = discharge_query.where(Admission.department_id == filters.department_id)
    values: dict[date, TrendPoint] = {}
    for query, field in ((visit_query, "visits"), (admission_query, "admissions"), (discharge_query, "discharges"), (revenue_query, "revenue")):
        for grouped_date, value in session.exec(query).all():
            day = grouped_date.date() if isinstance(grouped_date, datetime) else grouped_date
            point = values.setdefault(day, TrendPoint(date=day))
            setattr(point, field, value)
    return [values[day] for day in sorted(values)]


def departments(session: Session, filters: DashboardFilters) -> list[DepartmentPerformance]:
    start, end = _bounds(filters)
    rows = {item.id: DepartmentPerformance(department_id=item.id, department=item.name) for item in session.exec(select(Department).where(Department.is_active)).all()}
    for query, field, column in (
        (select(Appointment.department_id, func.count(Appointment.id)).where(Appointment.scheduled_at >= start, Appointment.scheduled_at < end).group_by(Appointment.department_id), "visits", Appointment.department_id),
        (select(Admission.department_id, func.count(Admission.id)).where(Admission.admitted_at >= start, Admission.admitted_at < end).group_by(Admission.department_id), "admissions", Admission.department_id),
        (select(Admission.department_id, func.count(Admission.id)).where(Admission.discharged_at >= start, Admission.discharged_at < end).group_by(Admission.department_id), "discharges", Admission.department_id),
    ):
        if filters.department_id:
            query = query.where(column == filters.department_id)
        for department_id, value in session.exec(query).all():
            if department_id in rows:
                setattr(rows[department_id], field, value)
    return list(rows.values())


def occupancy(session: Session, filters: DashboardFilters) -> list[OccupancyPoint]:
    query = select(Department.name, func.count(Bed.id), func.sum(func.cast(func.lower(Bed.status).in_(["occupied", "in_use"]), int))).join(Bed, Bed.department_id == Department.id, isouter=True).where(Department.is_active).group_by(Department.id, Department.name)
    if filters.department_id:
        query = query.where(Department.id == filters.department_id)
    points = []
    for name, total, occupied in session.exec(query).all():
        total = int(total or 0)
        occupied = int(occupied or 0)
        points.append(OccupancyPoint(department=name, total_beds=total, occupied_beds=occupied, occupancy_rate=round(occupied / total * 100, 1) if total else 0))
    return points


def revenue(session: Session, filters: DashboardFilters) -> list[RevenuePoint]:
    start, end = _bounds(filters)
    query = select(func.date_trunc("day", BillingRecord.billed_at), func.coalesce(func.sum(BillingRecord.amount), 0)).where(BillingRecord.billed_at >= start, BillingRecord.billed_at < end).group_by(func.date_trunc("day", BillingRecord.billed_at)).order_by(func.date_trunc("day", BillingRecord.billed_at))
    return [RevenuePoint(date=item.date() if isinstance(item, datetime) else item, revenue=value) for item, value in session.exec(query).all()]


def appointment_status(session: Session, filters: DashboardFilters) -> list[StatusPoint]:
    start, end = _bounds(filters)
    query = select(Appointment.status, func.count(Appointment.id)).where(Appointment.scheduled_at >= start, Appointment.scheduled_at < end).group_by(Appointment.status)
    if filters.department_id:
        query = query.where(Appointment.department_id == filters.department_id)
    return [StatusPoint(status=status, count=count) for status, count in session.exec(query).all()]


def insight(session: Session, filters: DashboardFilters) -> DashboardInsight:
    current = summary(session, filters).admissions
    duration = filters.end_date - filters.start_date + timedelta(days=1)
    previous = DashboardFilters(start_date=filters.start_date - duration, end_date=filters.start_date - timedelta(days=1), department_id=filters.department_id)
    prior = summary(session, previous).admissions
    change = round(((current - prior) / prior) * 100) if prior else (100 if current else 0)
    severity = "high" if change >= 20 else "medium" if change >= 10 else "low"
    direction = "increased" if change >= 0 else "decreased"
    return DashboardInsight(insight=f"Admissions {direction} {abs(change)}% compared with the previous period.", severity=severity, timestamp=datetime.now(UTC), source_metric="admissions")
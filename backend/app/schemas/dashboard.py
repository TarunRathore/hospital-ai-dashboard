from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel


class DashboardFilters(BaseModel):
    start_date: date
    end_date: date
    department_id: UUID | None = None


class DashboardSummary(BaseModel):
    total_patients: int = 0
    today_appointments: int = 0
    admissions: int = 0
    discharges: int = 0
    bed_occupancy: float = 0
    emergency_cases: int = 0
    pending_laboratory_reports: int = 0
    today_revenue: Decimal = Decimal("0.00")
    seeded_data: bool = False


class TrendPoint(BaseModel):
    date: date
    visits: int = 0
    admissions: int = 0
    discharges: int = 0
    revenue: Decimal = Decimal("0.00")


class DepartmentPerformance(BaseModel):
    department_id: UUID
    department: str
    visits: int = 0
    admissions: int = 0
    discharges: int = 0


class OccupancyPoint(BaseModel):
    department: str
    total_beds: int = 0
    occupied_beds: int = 0
    occupancy_rate: float = 0


class RevenuePoint(BaseModel):
    date: date
    revenue: Decimal = Decimal("0.00")


class StatusPoint(BaseModel):
    status: str
    count: int = 0


class DashboardInsight(BaseModel):
    insight: str
    severity: str
    timestamp: datetime
    source_metric: str

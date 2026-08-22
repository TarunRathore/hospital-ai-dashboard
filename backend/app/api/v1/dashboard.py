from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session

from app.api.deps import get_db
from app.core.responses import ApiSuccessResponse, success_response
from app.core.security import get_current_user
from app.models.auth import User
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
from app.services import dashboard_service

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


def filters(start_date: date = Query(...), end_date: date = Query(...), department_id: UUID | None = Query(default=None)) -> DashboardFilters:
    if end_date < start_date:
        raise HTTPException(status_code=422, detail="end_date must be on or after start_date")
    return DashboardFilters(start_date=start_date, end_date=end_date, department_id=department_id)


@router.get("/summary", response_model=ApiSuccessResponse[DashboardSummary])
def get_summary(query: DashboardFilters = Depends(filters), session: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return success_response(dashboard_service.summary(session, query))


@router.get("/trends", response_model=ApiSuccessResponse[list[TrendPoint]])
def get_trends(query: DashboardFilters = Depends(filters), session: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return success_response(dashboard_service.trends(session, query))


@router.get("/departments", response_model=ApiSuccessResponse[list[DepartmentPerformance]])
def get_departments(query: DashboardFilters = Depends(filters), session: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return success_response(dashboard_service.departments(session, query))


@router.get("/occupancy", response_model=ApiSuccessResponse[list[OccupancyPoint]])
def get_occupancy(query: DashboardFilters = Depends(filters), session: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return success_response(dashboard_service.occupancy(session, query))


@router.get("/revenue", response_model=ApiSuccessResponse[list[RevenuePoint]])
def get_revenue(query: DashboardFilters = Depends(filters), session: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return success_response(dashboard_service.revenue(session, query))


@router.get("/appointment-status", response_model=ApiSuccessResponse[list[StatusPoint]])
def get_appointment_status(query: DashboardFilters = Depends(filters), session: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return success_response(dashboard_service.appointment_status(session, query))


@router.get("/insights", response_model=ApiSuccessResponse[DashboardInsight])
def get_insight(query: DashboardFilters = Depends(filters), session: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return success_response(dashboard_service.insight(session, query))
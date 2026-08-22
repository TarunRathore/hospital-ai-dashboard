from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.api.deps import get_db
from app.core.responses import ApiSuccessResponse, success_response
from app.schemas.common import HealthData
from app.services.health_service import HealthService

router = APIRouter(tags=["health"])


@router.get("/health", response_model=ApiSuccessResponse[HealthData])
def health_check(session: Session = Depends(get_db)) -> ApiSuccessResponse[HealthData]:
    service = HealthService()
    data = service.get_health(session)
    return success_response(data, message="Service health check completed")

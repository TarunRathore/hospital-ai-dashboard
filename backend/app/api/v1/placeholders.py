from fastapi import APIRouter, Depends

from app.ai.orchestrator import AIOrchestrator
from app.core.exceptions import NotImplementedFeatureError
from app.core.responses import ApiSuccessResponse, success_response
from app.core.security import require_permission
from app.models.auth import User
from app.reports.generator import ReportGenerator
from app.schemas.common import AskAiRequest, PlaceholderData, ReportGenerateRequest

router = APIRouter(tags=["placeholders"])


def _placeholder(feature: str, message: str) -> ApiSuccessResponse[PlaceholderData]:
    return success_response(
        PlaceholderData(feature=feature, message=message),
        message="Endpoint scaffold available; business logic not implemented yet.",
    )


@router.post("/ai/ask", response_model=ApiSuccessResponse[PlaceholderData])
async def ask_hospital_ai(payload: AskAiRequest, _: User = Depends(require_permission("ai.use"))) -> ApiSuccessResponse[PlaceholderData]:
    orchestrator = AIOrchestrator()
    try:
        await orchestrator.ask(payload.question)
    except NotImplementedFeatureError as exc:
        return _placeholder(
            feature="ask_hospital_ai",
            message=str(exc),
        )
    return _placeholder("ask_hospital_ai", "Unexpected execution path.")


@router.post("/reports/generate", response_model=ApiSuccessResponse[PlaceholderData])
def generate_report(payload: ReportGenerateRequest, _: User = Depends(require_permission("reports.create"))) -> ApiSuccessResponse[PlaceholderData]:
    generator = ReportGenerator()
    try:
        generator.generate(payload.report_type, payload.parameters)
    except NotImplementedFeatureError as exc:
        return _placeholder(
            feature=f"report_generation:{payload.report_type}",
            message=str(exc),
        )
    return _placeholder("report_generation", "Unexpected execution path.")

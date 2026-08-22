from app.core.logging import get_logger
from app.workers.celery_app import celery_app

logger = get_logger(__name__)


@celery_app.task(name="reports.generate_report")
def generate_report_task(report_id: str, report_type: str) -> dict[str, str]:
    logger.info(
        "report_generation_queued",
        extra={"report_id": report_id, "report_type": report_type},
    )
    return {
        "report_id": report_id,
        "status": "not_implemented",
        "message": "Report generation worker scaffold is ready; implementation pending.",
    }

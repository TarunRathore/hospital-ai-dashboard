import redis
from sqlalchemy import text
from sqlmodel import Session

from app.core.config import Settings, get_settings
from app.core.logging import get_logger
from app.schemas.common import HealthData

logger = get_logger(__name__)


class HealthService:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    def check_database(self, session: Session) -> str:
        try:
            session.connection().execute(text("SELECT 1"))
            return "connected"
        except Exception as exc:
            logger.warning("database_health_check_failed", extra={"error": str(exc)})
            return "disconnected"

    def check_redis(self) -> str:
        try:
            client = redis.from_url(self.settings.redis_url, socket_connect_timeout=2)
            client.ping()
            return "connected"
        except Exception as exc:
            logger.warning("redis_health_check_failed", extra={"error": str(exc)})
            return "disconnected"

    def get_health(self, session: Session) -> HealthData:
        database_status = self.check_database(session)
        redis_status = self.check_redis()

        overall = (
            "healthy"
            if database_status == "connected" and redis_status == "connected"
            else "degraded"
        )

        return HealthData(
            status=overall,
            service=self.settings.app_name,
            version=self.settings.app_version,
            environment=self.settings.environment,
            database=database_status,
            redis=redis_status,
        )

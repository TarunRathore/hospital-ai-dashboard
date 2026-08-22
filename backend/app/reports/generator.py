from app.core.exceptions import NotImplementedFeatureError


class ReportGenerator:
    def generate(self, report_type: str, parameters: dict) -> dict[str, str]:
        raise NotImplementedFeatureError(f"report_generation:{report_type}")

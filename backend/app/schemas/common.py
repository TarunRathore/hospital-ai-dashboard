from pydantic import BaseModel, Field


class HealthData(BaseModel):
    status: str
    service: str
    version: str
    environment: str
    database: str
    redis: str


class PlaceholderData(BaseModel):
    feature: str
    status: str = "not_implemented"
    message: str


class AskAiRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)


class ReportGenerateRequest(BaseModel):
    report_type: str = Field(min_length=2, max_length=100)
    parameters: dict[str, str | int | float | bool] = Field(default_factory=dict)

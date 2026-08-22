from app.ai.provider import LLMMessage, get_llm_provider
from app.core.config import get_settings
from app.core.exceptions import NotImplementedFeatureError


class AIOrchestrator:
    def __init__(self) -> None:
        settings = get_settings()
        self.provider = get_llm_provider(settings.llm_provider, settings.llm_api_key)

    async def ask(self, question: str) -> dict[str, str]:
        settings = get_settings()
        if not settings.llm_api_key:
            raise NotImplementedFeatureError("ask_hospital_ai")

        await self.provider.complete([LLMMessage(role="user", content=question)])
        raise NotImplementedFeatureError("ask_hospital_ai")

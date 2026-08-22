from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class LLMMessage:
    role: str
    content: str


@dataclass
class LLMResponse:
    content: str
    provider: str
    model: str


class LLMProvider(ABC):
    @abstractmethod
    async def complete(self, messages: list[LLMMessage], *, model: str | None = None) -> LLMResponse:
        raise NotImplementedError


class UnconfiguredLLMProvider(LLMProvider):
    async def complete(self, messages: list[LLMMessage], *, model: str | None = None) -> LLMResponse:
        raise NotImplementedError("LLM provider is not configured")


def get_llm_provider(provider_name: str, api_key: str | None) -> LLMProvider:
    if not api_key:
        return UnconfiguredLLMProvider()
    # Provider-specific implementations will be added in the AI phase.
    return UnconfiguredLLMProvider()

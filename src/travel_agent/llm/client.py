from __future__ import annotations

import json
from typing import Any, Protocol, TypeVar

import httpx
from pydantic import BaseModel, ValidationError

from travel_agent.config import Settings

T = TypeVar("T", bound=BaseModel)


class LLMClient(Protocol):
    async def complete_json(self, prompt: str, schema: type[T]) -> T:
        ...


class LLMError(RuntimeError):
    pass


class OpenAICompatibleClient:
    def __init__(self, settings: Settings):
        self.settings = settings

    async def complete_json(self, prompt: str, schema: type[T]) -> T:
        payload = {
            "model": self.settings.llm_model,
            "messages": [
                {
                    "role": "system",
                    "content": "你是严谨的旅游规划结构化数据生成器。只输出符合用户要求的 JSON，不要输出 markdown。",
                },
                {"role": "user", "content": self._with_schema(prompt, schema)},
            ],
            "temperature": 0.4,
            "response_format": {"type": "json_object"},
        }
        headers = {"Authorization": f"Bearer {self.settings.llm_api_key}"}
        url = self.settings.llm_base_url.rstrip("/") + "/chat/completions"

        try:
            async with httpx.AsyncClient(timeout=self.settings.llm_timeout_seconds) as client:
                response = await client.post(url, headers=headers, json=payload)
                response.raise_for_status()
                data = response.json()
            content = data["choices"][0]["message"]["content"]
            return schema.model_validate_json(content)
        except (httpx.HTTPError, KeyError, json.JSONDecodeError, ValidationError) as exc:
            raise LLMError(f"LLM response could not be validated: {exc}") from exc

    @staticmethod
    def _with_schema(prompt: str, schema: type[BaseModel]) -> str:
        schema_json = json.dumps(schema.model_json_schema(), ensure_ascii=False)
        return f"{prompt}\n\n必须返回匹配以下 JSON Schema 的 JSON：\n{schema_json}"


class MockLLMClient:
    def __init__(self, fixtures: dict[type[BaseModel], dict[str, Any]] | None = None):
        self.fixtures = fixtures or {}

    async def complete_json(self, prompt: str, schema: type[T]) -> T:
        fixture = self.fixtures.get(schema)
        if fixture is None:
            raise LLMError(f"No mock fixture registered for {schema.__name__}")
        return schema.model_validate(fixture)


def create_llm_client(settings: Settings) -> LLMClient:
    if settings.llm_enabled:
        return OpenAICompatibleClient(settings)
    return MockLLMClient()
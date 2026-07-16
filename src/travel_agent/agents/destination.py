from __future__ import annotations

from travel_agent.llm.client import LLMClient, LLMError
from travel_agent.models.schemas import DestinationPlan, PlannerState
from travel_agent.tools.mock_data import pick_destination


class DestinationAgent:
    name = "DestinationAgent"

    def __init__(self, llm: LLMClient):
        self.llm = llm

    async def run(self, state: PlannerState) -> PlannerState:
        if state.preferences is None:
            raise ValueError("preferences must be prepared before destination planning")

        prompt = (
            "根据以下偏好推荐一个主目的地和两个备选目的地。"
            "要求目的地适合预算、天数、兴趣和旅行节奏。\n"
            f"偏好：{state.preferences.model_dump_json()}"
        )
        try:
            state.destination = await self.llm.complete_json(prompt, DestinationPlan)
            state.add_trace(self.name, "ok", "已使用 LLM 推荐目的地。")
        except LLMError:
            state.destination = pick_destination(state.preferences.budget_cny, state.preferences.days)
            state.add_trace(self.name, "fallback", "LLM 不可用，已使用本地目的地规则。")
        return state
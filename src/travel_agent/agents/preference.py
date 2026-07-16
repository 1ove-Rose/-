from __future__ import annotations

from travel_agent.models.schemas import PlannerState, Preferences
from travel_agent.tools.mock_data import STYLE_INTERESTS


class PreferenceAgent:
    name = "PreferenceAgent"

    async def run(self, state: PlannerState) -> PlannerState:
        request = state.request
        interests = request.interests or STYLE_INTERESTS[request.style]
        pace = "relaxed" if "不要太赶" in request.notes or request.style.value == "luxury" else "balanced"
        state.preferences = Preferences(
            departure_city=request.departure_city,
            start_date=request.start_date,
            end_date=request.end_date,
            days=request.days,
            nights=request.nights,
            budget_cny=request.budget_cny,
            travelers=request.travelers,
            style=request.style,
            interests=interests,
            pace=pace,
            notes=request.notes,
        )
        state.add_trace(self.name, "ok", "已标准化用户偏好和旅行节奏。")
        return state
from __future__ import annotations

from travel_agent.models.schemas import PlannerState
from travel_agent.tools.mock_data import generate_activity_plan


class ActivityAgent:
    name = "ActivityAgent"

    async def run(self, state: PlannerState) -> PlannerState:
        if state.preferences is None:
            raise ValueError("preferences are required before activity planning")

        state.activities = generate_activity_plan(
            start_date=state.preferences.start_date,
            days=state.preferences.days,
            style=state.preferences.style,
            adjustment_rounds=state.adjustment_rounds,
        )
        state.add_trace(self.name, "ok", "已生成每日活动时间槽。")
        return state
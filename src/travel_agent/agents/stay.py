from __future__ import annotations

from travel_agent.models.schemas import PlannerState, StayPlan, TravelStyle


class StayAgent:
    name = "StayAgent"

    async def run(self, state: PlannerState) -> PlannerState:
        if state.preferences is None or state.destination is None:
            raise ValueError("preferences and destination are required before stay planning")

        style_price = {
            TravelStyle.budget: ("经济型酒店/民宿", 320),
            TravelStyle.comfort: ("舒适型精品酒店", 560),
            TravelStyle.luxury: ("高端设计酒店", 1200),
        }
        hotel_type, nightly = style_price[state.preferences.style]
        nightly = int(nightly * max(0.6, 1 - state.adjustment_rounds * 0.18))
        total = nightly * state.preferences.nights
        state.stay = StayPlan(
            area="交通便利的核心城区",
            hotel_type=hotel_type,
            nights=state.preferences.nights,
            cost_per_night_cny=nightly,
            total_cost_cny=total,
            reason="优先选择交通便利区域，减少跨城和景点间移动成本。",
        )
        state.add_trace(self.name, "ok", "已生成住宿建议。")
        return state
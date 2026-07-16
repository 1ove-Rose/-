from __future__ import annotations

from travel_agent.models.schemas import PlannerState, TransportPlan, TravelStyle


class TransportAgent:
    name = "TransportAgent"

    async def run(self, state: PlannerState) -> PlannerState:
        if state.preferences is None or state.destination is None:
            raise ValueError("preferences and destination are required before transport planning")

        base = 900 if state.preferences.style == TravelStyle.budget else 1400
        if state.preferences.style == TravelStyle.luxury:
            base = 2600
        discount = max(0.65, 1 - state.adjustment_rounds * 0.12)
        cost = int(base * state.preferences.travelers * discount)
        city = state.destination.selected.city
        state.transport = TransportPlan(
            mode="flight/train estimate",
            provider_hint="mock-estimator",
            outbound=f"{state.preferences.departure_city} → {city}",
            inbound=f"{city} → {state.preferences.departure_city}",
            cost_cny=cost,
            notes="第一版使用估算价格，后续可替换为真实航班或火车票 API。",
        )
        state.add_trace(self.name, "ok", "已生成交通估算方案。")
        return state
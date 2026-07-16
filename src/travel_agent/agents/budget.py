from __future__ import annotations

from travel_agent.models.schemas import BudgetBreakdown, PlannerState


class BudgetAgent:
    name = "BudgetAgent"

    async def run(self, state: PlannerState) -> PlannerState:
        if state.preferences is None or state.transport is None or state.stay is None or state.activities is None:
            raise ValueError("transport, stay and activities are required before budget planning")

        transport = state.transport.cost_cny
        stay = state.stay.total_cost_cny
        activities = state.activities.total_cost_cny
        buffer = int((transport + stay + activities) * 0.08)
        total = transport + stay + activities + buffer
        over = max(total - state.preferences.budget_cny, 0)
        suggestions = self._suggest(over)
        state.budget = BudgetBreakdown(
            transport_cny=transport,
            stay_cny=stay,
            activity_cny=activities,
            buffer_cny=buffer,
            total_cny=total,
            budget_cny=state.preferences.budget_cny,
            within_budget=over == 0,
            over_budget_cny=over,
            suggestions=suggestions,
        )
        state.add_trace(self.name, "ok", "已完成预算汇总和超预算判断。")
        return state

    @staticmethod
    def _suggest(over_budget_cny: int) -> list[str]:
        if over_budget_cny <= 0:
            return ["当前方案在预算内，建议保留 8% 机动金。"]
        return [
            "降低住宿档位或选择非核心商圈住宿。",
            "减少高价演出、门票和付费体验，增加城市漫步类活动。",
            "优先选择火车/早晚班机等更低成本交通方案。",
        ]
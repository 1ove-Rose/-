from __future__ import annotations

from travel_agent.models.schemas import ItineraryResult, PlannerState


class ItineraryWriter:
    name = "ItineraryWriter"

    async def run(self, state: PlannerState, llm_enabled: bool) -> ItineraryResult:
        if not all([state.destination, state.transport, state.stay, state.activities, state.budget]):
            raise ValueError("planner state is incomplete")

        destination = state.destination.selected
        markdown = self._render_markdown(state)
        state.add_trace(self.name, "ok", "已汇总最终行程。")
        return ItineraryResult(
            destination=destination,
            alternatives=state.destination.alternatives,
            transport=state.transport,
            stay=state.stay,
            activities=state.activities,
            budget=state.budget,
            adjustment_rounds=state.adjustment_rounds,
            llm_enabled=llm_enabled,
            summary_markdown=markdown,
            traces=state.traces,
        )

    @staticmethod
    def _render_markdown(state: PlannerState) -> str:
        assert state.destination and state.transport and state.stay and state.activities and state.budget
        destination = state.destination.selected
        lines = [
            f"# {destination.city} {state.request.days} 天游",
            "",
            f"**推荐理由**：{destination.reason}",
            f"**亮点**：{'、'.join(destination.highlights)}",
            "",
            "## 交通与住宿",
            f"- 交通：{state.transport.outbound} / {state.transport.inbound}，预计 ¥{state.transport.cost_cny}",
            f"- 住宿：{state.stay.area}，{state.stay.hotel_type}，¥{state.stay.cost_per_night_cny}/晚 × {state.stay.nights} 晚",
            "",
            "## 每日行程",
        ]
        for day in state.activities.days:
            lines.append(f"### Day {day.day} · {day.date} · {day.theme}")
            for item in day.activities:
                lines.append(f"- {item.slot.value}: {item.title}（{item.duration_hours}h，¥{item.cost_cny}）")
            lines.append("")
        lines.extend(
            [
                "## 预算",
                f"- 交通：¥{state.budget.transport_cny}",
                f"- 住宿：¥{state.budget.stay_cny}",
                f"- 活动：¥{state.budget.activity_cny}",
                f"- 机动金：¥{state.budget.buffer_cny}",
                f"- 总计：¥{state.budget.total_cny} / 预算 ¥{state.budget.budget_cny}",
                f"- 状态：{'预算内' if state.budget.within_budget else f'超预算 ¥{state.budget.over_budget_cny}'}",
            ]
        )
        if state.budget.suggestions:
            lines.append("")
            lines.append("## 调整建议")
            lines.extend(f"- {item}" for item in state.budget.suggestions)
        return "\n".join(lines)
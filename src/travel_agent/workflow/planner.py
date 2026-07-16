from __future__ import annotations

import asyncio

from travel_agent.agents import (
    ActivityAgent,
    BudgetAgent,
    DestinationAgent,
    ItineraryWriter,
    PreferenceAgent,
    StayAgent,
    TransportAgent,
)
from travel_agent.config import Settings, get_settings
from travel_agent.llm.client import create_llm_client
from travel_agent.models.schemas import ItineraryResult, PlannerState, TravelRequest


class TravelPlanner:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()
        self.llm = create_llm_client(self.settings)
        self.preference_agent = PreferenceAgent()
        self.destination_agent = DestinationAgent(self.llm)
        self.transport_agent = TransportAgent()
        self.stay_agent = StayAgent()
        self.activity_agent = ActivityAgent()
        self.budget_agent = BudgetAgent()
        self.writer = ItineraryWriter()

    async def plan(self, request: TravelRequest) -> ItineraryResult:
        state = PlannerState(request=request)
        state = await self.preference_agent.run(state)
        state = await self.destination_agent.run(state)

        while True:
            await self._plan_parallel_parts(state)
            state = await self.budget_agent.run(state)
            if state.budget and state.budget.within_budget:
                break
            if state.adjustment_rounds >= self.settings.max_budget_adjustment_rounds:
                break
            state.adjustment_rounds += 1
            state.add_trace("AdjustmentPolicy", "adjusted", f"第 {state.adjustment_rounds} 轮降级：压缩交通、住宿和活动预算。")

        return await self.writer.run(state, llm_enabled=self.settings.llm_enabled)

    async def _plan_parallel_parts(self, state: PlannerState) -> None:
        base_trace_count = len(state.traces)
        transport_state, stay_state, activity_state = await asyncio.gather(
            self.transport_agent.run(state.model_copy(deep=True)),
            self.stay_agent.run(state.model_copy(deep=True)),
            self.activity_agent.run(state.model_copy(deep=True)),
        )
        state.transport = transport_state.transport
        state.stay = stay_state.stay
        state.activities = activity_state.activities
        state.traces.extend(transport_state.traces[base_trace_count:])
        state.traces.extend(stay_state.traces[base_trace_count:])
        state.traces.extend(activity_state.traces[base_trace_count:])


def plan_trip_sync(request: TravelRequest) -> ItineraryResult:
    return asyncio.run(TravelPlanner().plan(request))
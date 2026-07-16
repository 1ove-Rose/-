from datetime import date

import pytest

from travel_agent.config import Settings
from travel_agent.models.schemas import TravelRequest, TravelStyle
from travel_agent.workflow.planner import TravelPlanner


@pytest.mark.asyncio
async def test_planner_returns_budgeted_itinerary() -> None:
    planner = TravelPlanner(Settings(llm_api_key="", max_budget_adjustment_rounds=3))
    result = await planner.plan(
        TravelRequest(
            departure_city="上海",
            start_date=date(2026, 8, 1),
            end_date=date(2026, 8, 5),
            budget_cny=8000,
            travelers=2,
            style=TravelStyle.comfort,
            interests=["美食", "历史"],
            notes="不要太赶",
        )
    )

    assert result.destination.city
    assert len(result.activities.days) == 4
    assert result.budget.total_cny > 0
    assert result.budget.within_budget
    assert result.adjustment_rounds <= 3
    assert any(trace.agent == "BudgetAgent" for trace in result.traces)


@pytest.mark.asyncio
async def test_planner_keeps_result_when_still_over_budget_after_adjustments() -> None:
    planner = TravelPlanner(Settings(llm_api_key="", max_budget_adjustment_rounds=2))
    result = await planner.plan(
        TravelRequest(
            departure_city="北京",
            start_date=date(2026, 10, 1),
            end_date=date(2026, 10, 6),
            budget_cny=1200,
            travelers=2,
            style=TravelStyle.luxury,
            interests=["艺术文化"],
        )
    )

    assert result.budget.total_cny > result.budget.budget_cny
    assert not result.budget.within_budget
    assert result.adjustment_rounds == 2
    assert result.budget.suggestions
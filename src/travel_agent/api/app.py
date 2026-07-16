from __future__ import annotations

from fastapi import FastAPI

from travel_agent.config import get_settings
from travel_agent.models.schemas import ItineraryResult, TravelRequest
from travel_agent.workflow.planner import TravelPlanner

app = FastAPI(title="Travel Agent", version="0.1.0")


@app.get("/api/health")
def health() -> dict[str, object]:
    settings = get_settings()
    return {
        "status": "ok",
        "service": "travel-agent",
        "llm_enabled": settings.llm_enabled,
        "max_budget_adjustment_rounds": settings.max_budget_adjustment_rounds,
    }


@app.post("/api/plan", response_model=ItineraryResult)
async def plan_trip(request: TravelRequest) -> ItineraryResult:
    planner = TravelPlanner()
    return await planner.plan(request)
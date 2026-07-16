from __future__ import annotations

from datetime import date
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator


class TravelStyle(StrEnum):
    budget = "budget"
    comfort = "comfort"
    luxury = "luxury"


class TimeSlot(StrEnum):
    morning = "morning"
    afternoon = "afternoon"
    evening = "evening"


class TravelRequest(BaseModel):
    departure_city: str = Field(..., min_length=1, description="出发城市")
    start_date: date
    end_date: date
    budget_cny: int = Field(..., gt=0)
    travelers: int = Field(default=1, ge=1, le=20)
    style: TravelStyle = TravelStyle.comfort
    interests: list[str] = Field(default_factory=list)
    notes: str = ""

    @field_validator("departure_city")
    @classmethod
    def strip_departure_city(cls, value: str) -> str:
        return value.strip()

    @field_validator("interests")
    @classmethod
    def normalize_interests(cls, values: list[str]) -> list[str]:
        return [item.strip() for item in values if item.strip()]

    @model_validator(mode="after")
    def validate_dates(self) -> TravelRequest:
        if self.end_date <= self.start_date:
            raise ValueError("end_date must be later than start_date")
        return self

    @property
    def days(self) -> int:
        return (self.end_date - self.start_date).days

    @property
    def nights(self) -> int:
        return max(self.days - 1, 1)


class Preferences(BaseModel):
    departure_city: str
    start_date: date
    end_date: date
    days: int
    nights: int
    budget_cny: int
    travelers: int
    style: TravelStyle
    interests: list[str]
    pace: Literal["relaxed", "balanced", "intensive"] = "balanced"
    notes: str = ""


class DestinationOption(BaseModel):
    city: str
    country: str
    reason: str
    highlights: list[str]
    estimated_daily_cost_cny: int = Field(..., ge=0)
    fit_score: int = Field(..., ge=0, le=100)


class DestinationPlan(BaseModel):
    selected: DestinationOption
    alternatives: list[DestinationOption] = Field(default_factory=list)


class TransportPlan(BaseModel):
    mode: str
    provider_hint: str
    outbound: str
    inbound: str
    cost_cny: int = Field(..., ge=0)
    notes: str = ""


class StayPlan(BaseModel):
    area: str
    hotel_type: str
    nights: int = Field(..., ge=1)
    cost_per_night_cny: int = Field(..., ge=0)
    total_cost_cny: int = Field(..., ge=0)
    reason: str


class ActivityItem(BaseModel):
    slot: TimeSlot
    title: str
    duration_hours: float = Field(..., gt=0, le=8)
    cost_cny: int = Field(..., ge=0)
    reason: str = ""


class DayPlan(BaseModel):
    day: int = Field(..., ge=1)
    date: date
    theme: str
    activities: list[ActivityItem]

    @property
    def cost_cny(self) -> int:
        return sum(item.cost_cny for item in self.activities)


class ActivityPlan(BaseModel):
    days: list[DayPlan]

    @property
    def total_cost_cny(self) -> int:
        return sum(day.cost_cny for day in self.days)


class BudgetBreakdown(BaseModel):
    transport_cny: int = Field(..., ge=0)
    stay_cny: int = Field(..., ge=0)
    activity_cny: int = Field(..., ge=0)
    buffer_cny: int = Field(..., ge=0)
    total_cny: int = Field(..., ge=0)
    budget_cny: int = Field(..., ge=0)
    within_budget: bool
    over_budget_cny: int = Field(..., ge=0)
    suggestions: list[str] = Field(default_factory=list)


class AgentTrace(BaseModel):
    agent: str
    status: Literal["ok", "fallback", "adjusted"]
    message: str


class PlannerState(BaseModel):
    request: TravelRequest
    preferences: Preferences | None = None
    destination: DestinationPlan | None = None
    transport: TransportPlan | None = None
    stay: StayPlan | None = None
    activities: ActivityPlan | None = None
    budget: BudgetBreakdown | None = None
    adjustment_rounds: int = 0
    traces: list[AgentTrace] = Field(default_factory=list)

    def add_trace(self, agent: str, status: Literal["ok", "fallback", "adjusted"], message: str) -> None:
        self.traces.append(AgentTrace(agent=agent, status=status, message=message))


class ItineraryResult(BaseModel):
    destination: DestinationOption
    alternatives: list[DestinationOption]
    transport: TransportPlan
    stay: StayPlan
    activities: ActivityPlan
    budget: BudgetBreakdown
    adjustment_rounds: int
    llm_enabled: bool
    summary_markdown: str
    traces: list[AgentTrace]
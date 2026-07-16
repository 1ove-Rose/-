from __future__ import annotations

from datetime import timedelta

from travel_agent.models.schemas import (
    ActivityItem,
    ActivityPlan,
    DayPlan,
    DestinationOption,
    DestinationPlan,
    TimeSlot,
    TravelStyle,
)


STYLE_INTERESTS: dict[TravelStyle, list[str]] = {
    TravelStyle.budget: ["城市漫步", "本地美食", "公共交通"],
    TravelStyle.comfort: ["美食", "历史", "自然风光"],
    TravelStyle.luxury: ["精品酒店", "私享体验", "艺术文化"],
}


DESTINATION_POOL = [
    DestinationOption(
        city="成都",
        country="中国",
        reason="美食密度高、节奏舒适，适合第一次构建可执行的城市旅行计划。",
        highlights=["宽窄巷子", "武侯祠", "人民公园", "熊猫基地"],
        estimated_daily_cost_cny=620,
        fit_score=91,
    ),
    DestinationOption(
        city="厦门",
        country="中国",
        reason="海岛、街区和轻徒步组合清晰，适合轻松拍照和慢节奏行程。",
        highlights=["鼓浪屿", "沙坡尾", "园林植物园", "环岛路"],
        estimated_daily_cost_cny=720,
        fit_score=88,
    ),
    DestinationOption(
        city="西安",
        country="中国",
        reason="历史主题突出，活动边界明确，预算可控。",
        highlights=["兵马俑", "古城墙", "陕西历史博物馆", "回民街"],
        estimated_daily_cost_cny=580,
        fit_score=86,
    ),
]


ACTIVITY_TEMPLATES = {
    TimeSlot.morning: [
        ("城市地标与街区漫步", 2.5, 60),
        ("主题博物馆参观", 3.0, 80),
        ("本地市场早餐探索", 2.0, 50),
    ],
    TimeSlot.afternoon: [
        ("核心景点深度游览", 3.0, 160),
        ("特色咖啡馆与拍照路线", 2.0, 120),
        ("自然公园轻徒步", 3.0, 100),
    ],
    TimeSlot.evening: [
        ("地方菜晚餐", 1.5, 180),
        ("夜景散步", 1.5, 40),
        ("文化演出或小剧场", 2.0, 260),
    ],
}


def pick_destination(budget_cny: int, days: int) -> DestinationPlan:
    affordable = sorted(
        DESTINATION_POOL,
        key=lambda item: (budget_cny // max(days, 1) >= item.estimated_daily_cost_cny, item.fit_score),
        reverse=True,
    )
    return DestinationPlan(selected=affordable[0], alternatives=affordable[1:3])


def generate_activity_plan(start_date, days: int, style: TravelStyle, adjustment_rounds: int = 0) -> ActivityPlan:
    cost_factor = max(0.55, 1 - adjustment_rounds * 0.15)
    day_plans: list[DayPlan] = []
    for index in range(days):
        activities: list[ActivityItem] = []
        for slot, templates in ACTIVITY_TEMPLATES.items():
            title, duration, cost = templates[(index + len(slot.value)) % len(templates)]
            if style == TravelStyle.luxury:
                cost = int(cost * 1.45)
            elif style == TravelStyle.budget:
                cost = int(cost * 0.75)
            activities.append(
                ActivityItem(
                    slot=slot,
                    title=title,
                    duration_hours=duration,
                    cost_cny=int(cost * cost_factor),
                    reason="匹配当前兴趣和节奏，保留足够交通与休息时间。",
                )
            )
        day_plans.append(
            DayPlan(
                day=index + 1,
                date=start_date + timedelta(days=index),
                theme=f"第 {index + 1} 天：城市体验与兴趣探索",
                activities=activities,
            )
        )
    return ActivityPlan(days=day_plans)
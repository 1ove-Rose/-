from __future__ import annotations

from datetime import date, timedelta

import streamlit as st

from travel_agent.models.schemas import TravelRequest, TravelStyle
from travel_agent.workflow.planner import plan_trip_sync


st.set_page_config(page_title="旅游行程规划智能体", layout="wide")
st.title("旅游行程规划智能体")
st.caption("多 Agent 工作流：偏好补全 → 目的地推荐 → 交通/住宿/活动并行规划 → 预算闭环")

with st.sidebar:
    st.header("旅行偏好")
    departure_city = st.text_input("出发城市", value="上海")
    start_date = st.date_input("开始日期", value=date.today() + timedelta(days=30))
    end_date = st.date_input("结束日期", value=date.today() + timedelta(days=34))
    budget_cny = st.number_input("总预算（元）", min_value=500, value=8000, step=500)
    travelers = st.number_input("人数", min_value=1, max_value=20, value=2, step=1)
    style = st.selectbox("旅行风格", options=[item.value for item in TravelStyle], index=1)
    interests_text = st.text_input("兴趣标签，用逗号分隔", value="美食, 历史, 自然风光")
    notes = st.text_area("特殊要求", value="不要太赶，适合拍照")
    submitted = st.button("生成行程", type="primary", use_container_width=True)

if submitted:
    interests = [item.strip() for item in interests_text.replace("，", ",").split(",") if item.strip()]
    try:
        request = TravelRequest(
            departure_city=departure_city,
            start_date=start_date,
            end_date=end_date,
            budget_cny=int(budget_cny),
            travelers=int(travelers),
            style=TravelStyle(style),
            interests=interests,
            notes=notes,
        )
        with st.spinner("Agent 正在规划行程..."):
            result = plan_trip_sync(request)
    except Exception as exc:
        st.error(f"生成失败：{exc}")
    else:
        left, right = st.columns([2, 1])
        with left:
            st.markdown(result.summary_markdown)
        with right:
            st.subheader("预算概览")
            st.metric("总计", f"¥{result.budget.total_cny}", f"预算 ¥{result.budget.budget_cny}")
            st.progress(min(result.budget.total_cny / result.budget.budget_cny, 1.0))
            st.write("预算内" if result.budget.within_budget else f"超预算 ¥{result.budget.over_budget_cny}")
            st.subheader("Agent 轨迹")
            for trace in result.traces:
                st.write(f"- **{trace.agent}** [{trace.status}] {trace.message}")
            st.caption(f"LLM enabled: {result.llm_enabled} · adjustment rounds: {result.adjustment_rounds}")
else:
    st.info("填写左侧偏好后点击生成行程。")
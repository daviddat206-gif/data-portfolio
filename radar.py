"""Phần 2 - Radar (Scatterpolar) + Phần 5 - Tooltip (hovertemplate / customdata / hover_data)."""
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import config
from data_loader import load_skills

DATASETS = {
    "Mức độ thành thạo": ("proficiency", "#2E75B6"),
    "Độ phủ dự án (%)": ("coverage_pct", "#ED7D31"),
    "Kinh nghiệm (quy đổi 0-100)": ("experience_score", "#70AD47"),
}


def build_radar(df, chosen):
    fig = go.Figure()
    names = df["skill_name"].tolist()
    custom = df[["skill_category", "description", "experience_months", "project_count"]].values.tolist()
    theta, custom = names + names[:1], custom + custom[:1]
    for label in chosen:
        col, color = DATASETS[label]
        r = df[col].tolist()
        fig.add_trace(go.Scatterpolar(
            r=r + r[:1], theta=theta, name=label, fill="toself", customdata=custom,
            line=dict(color=color, width=2),
            hovertemplate=(
                "<b>%{theta}</b> (%{customdata[0]})<br>"
                + label + ": <b>%{r}</b>/100<br>"
                "Kinh nghiệm: %{customdata[2]} tháng · %{customdata[3]} dự án<br>"
                "<i>%{customdata[1]}</i><extra></extra>"
            ),
        ))
    fig.update_traces(opacity=0.45, marker=dict(size=7))
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100], tickvals=[0, 20, 40, 60, 80, 100])),
        legend=dict(orientation="h", y=-0.1), margin=dict(l=60, r=60, t=40, b=40), height=520,
        hoverlabel=dict(align="left"),
    )
    return fig


def build_experience_bar(df):
    fig = px.bar(
        df.sort_values("experience_months"), x="experience_months", y="skill_name", orientation="h",
        color="skill_category",
        labels={"experience_months": "Số tháng kinh nghiệm", "skill_name": "Kỹ năng", "skill_category": "Nhóm"},
        hover_data={"experience_months": True, "project_count": True, "last_used_date": True,
                    "skill_name": False, "skill_category": True},
    )
    fig.update_layout(height=380, margin=dict(l=10, r=10, t=30, b=10))
    return fig


def render():
    st.header("2. Biểu đồ Radar năng lực chuyên môn")
    skills = load_skills()
    groups = list(config.GROUP_INFO.keys())
    c1, c2 = st.columns(2)
    chosen_groups = c1.multiselect("Chọn nhóm kỹ năng", groups, default=groups, key="radar_groups")
    chosen_sets = c2.multiselect("Bật/tắt bộ dữ liệu để so sánh", list(DATASETS),
                                 default=list(DATASETS)[:2], key="radar_sets")
    df = skills[skills["skill_category"].isin(chosen_groups)].reset_index(drop=True)
    if not chosen_sets or df.empty:
        st.warning("Hãy chọn ít nhất 1 nhóm kỹ năng và 1 bộ dữ liệu.")
        return
    if len(df) < 3:
        st.info("Radar cần ít nhất 3 trục kỹ năng - hãy chọn thêm nhóm. Tạm hiển thị dạng cột.")
        st.plotly_chart(build_experience_bar(df), use_container_width=True)
        return
    st.plotly_chart(build_radar(df, chosen_sets), use_container_width=True)
    st.caption(
        f"Thang 0-100. Mức thành thạo = {int(config.W_EXPERIENCE*100)}% theo thời gian dùng "
        f"(tối đa {config.EXP_CAP_MONTHS} tháng) + {int(config.W_COVERAGE*100)}% theo độ phủ dự án. "
        "Di chuột vào điểm bất kỳ để xem tooltip."
    )
    st.subheader("Kinh nghiệm theo kỹ năng")
    st.plotly_chart(build_experience_bar(df), use_container_width=True)

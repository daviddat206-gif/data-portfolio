"""Phần 1 - Tổng quan năng lực: Card từng nhóm kỹ năng, chọn nhóm để xem chi tiết."""
import streamlit as st

import config
from data_loader import load_skills


def _select(group: str):
    st.session_state["selected_group"] = group


def render():
    st.header("1. Tổng quan năng lực xử lý dữ liệu")
    skills = load_skills()
    cols = st.columns(3)
    for i, (g, info) in enumerate(config.GROUP_INFO.items()):
        members = skills[skills["skill_category"] == g]
        with cols[i % 3].container(border=True):
            st.subheader(f"{info['icon']} {g}")
            st.caption(info["desc"])
            st.metric("Số kỹ năng", len(members))
            st.write(" · ".join(members["skill_name"]))
            st.button("Xem chi tiết", key=f"btn_{g}", on_click=_select, args=(g,), use_container_width=True)

    selected = st.session_state.get("selected_group")
    if not selected:
        st.info("Bấm “Xem chi tiết” ở một nhóm để xem các kỹ năng thành phần.")
        return
    st.divider()
    info = config.GROUP_INFO[selected]
    st.subheader(f"{info['icon']} Chi tiết nhóm: {selected}")
    st.write(info["desc"])
    for _, r in skills[skills["skill_category"] == selected].iterrows():
        with st.container(border=True):
            c1, c2 = st.columns([3, 2])
            c1.markdown(f"**{r['skill_name']}** - {r['description']}")
            c1.progress(int(r["proficiency"]) / 100, text=f"Mức thành thạo: {int(r['proficiency'])}/100")
            c2.write(f"Kinh nghiệm: **{r['experience_months']} tháng**")
            c2.write(f"Dùng trong **{r['project_count']} dự án** ({r['projects']})")
            c2.write(f"Lần cuối sử dụng: {r['last_used_date']}")

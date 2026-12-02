import streamlit as st

import intro, overview, project_detail, project_filter, radar

st.set_page_config(page_title="Hồ sơ năng lực Data Analyst", page_icon="📊", layout="wide")

intro.render_banner()

t0, t1, t2, t3, t4 = st.tabs(["👤 Giới thiệu", "1. Tổng quan kỹ năng", "2. Radar năng lực",
                              "3. Lọc dự án", "4. Chi tiết dự án"])
with t0:
    intro.render()
with t1:
    overview.render()
with t2:
    radar.render()
with t3:
    project_filter.render()
with t4:
    project_detail.render()

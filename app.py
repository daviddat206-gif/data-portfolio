import streamlit as st

import intro, overview, project_detail, project_filter, radar
import ho_so, dashboard, cau_chuyen, lab8_ml, lab7_weather

st.set_page_config(page_title="Hồ sơ năng lực Data Analyst", page_icon="📊", layout="wide")

intro.render_banner()
f = dashboard.sidebar_filters()   # bộ lọc dùng chung cho các tab 5-9

t0, t1, t2, t3, t4, t5, t6, t7, t8, t9, t10, t11, t12 = st.tabs([
    "👤 Hồ sơ cá nhân", "1. Tổng quan kỹ năng", "2. Radar năng lực", "3. Lọc dự án", "4. Chi tiết dự án",
    "5. KPI cá nhân", "6. Kết quả học tập", "7. Phát triển kỹ năng", "8. Năng lực nổi bật", "9. Chứng chỉ & dự án", "10. Câu chuyện dữ liệu", "11. Lab 8 - Học máy", "12. Lab 7 - Thời tiết Hải Phòng"])
with t0:
    ho_so.render()
with t1:
    overview.render()
with t2:
    radar.render()
with t3:
    project_filter.render()
with t4:
    project_detail.render()
with t5:
    dashboard.render_kpi(f)
with t6:
    dashboard.render_study(f)
with t7:
    dashboard.render_skills(f)
with t8:
    dashboard.render_competency(f)
with t9:
    dashboard.render_cert_project(f)
with t10:
    cau_chuyen.render_story()
with t11:
    lab8_ml.render()
with t12:
    lab7_weather.render()

"""Phần 4 - Chi tiết từng dự án."""
from pathlib import Path

import pandas as pd
import streamlit as st

import project_demos
from data_loader import load_projects

ROOT = Path(__file__).resolve().parent


def render():
    st.header("4. Chi tiết dự án phân tích dữ liệu")
    projects = load_projects().set_index("project_id")
    ids = list(projects.index)
    if "selected_project" not in st.session_state:
        st.session_state["selected_project"] = ids[0]
    pid = st.selectbox("Chọn dự án", ids, key="selected_project",
                       format_func=lambda i: f"{i} - {projects.loc[i, 'name']}")
    p = projects.loc[pid]

    st.subheader(p["name"])
    st.markdown("#### 🎯 Giới thiệu bài toán")
    st.write(p["description"] or p["problem"])

    st.markdown("#### 🗂️ Dataset")
    c1, c2, c3 = st.columns(3)
    c1.metric("Số dòng", f"{int(p['rows']):,}" if p["rows"] else "Chưa cập nhật")
    c2.metric("Số cột", int(p["cols"]) if p["cols"] else "Chưa cập nhật")
    c3.metric("Loại dữ liệu", ", ".join(p["data_type"]))
    st.write(f"**Nguồn:** {p['source']}  \n**Kiểu dữ liệu:** {p['dtypes']}")
    if p["sample_csv"] and (ROOT / p["sample_csv"]).exists():
        with st.expander("Xem dataset mẫu"):
            st.dataframe(pd.read_csv(ROOT / p["sample_csv"]).head(20), use_container_width=True)

    st.markdown("#### 🧼 Data Preprocessing")
    for s in p["preprocessing"]:
        st.markdown(f"- {s}")
    st.markdown("#### 🔍 Exploratory Data Analysis")
    for s in p["eda"]:
        st.markdown(f"- {s}")

    st.markdown("#### 📊 Data Visualization")
    shown = False
    for img in p["visuals"]:
        if (ROOT / img).exists():
            st.image(str(ROOT / img), use_container_width=True)
            shown = True
    if not shown:
        st.info("Chưa có ảnh. Bỏ ảnh dashboard vào thư mục assets/ rồi khai báo đường dẫn trong config.py.")

    st.markdown("#### ✅ Results")
    st.write(p["results"])
    st.markdown("#### 🛠️ Tools & Technologies")
    st.write(", ".join(p["all_tech"]) or "-")

    links = [(n, u) for n, u in [("GitHub", p["github"]), ("Google Colab", p["colab"]), ("Demo", p["demo"])] if u]
    if links:
        for n, u in links:
            st.link_button(n, u)
    else:
        st.caption("Chưa có liên kết GitHub / Colab - thêm vào config.py nếu có.")

    # Bản demo chạy trực tiếp (PRJ002: thời tiết Hải Phòng, PRJ003: giá nhà) - xem project_demos.py
    project_demos.render_demo(pid)

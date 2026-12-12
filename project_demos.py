"""
project_demos.py - Gắn bản demo (app thật) vào trang chi tiết của từng dự án.

Cách dùng trong project_detail.py (cuối hàm render, sau khi đã biết mã dự án đang xem):

    import project_demos
    project_demos.render_demo(project_id)      # ví dụ "PRJ002"

Dự án nào không có trong DEMOS thì hàm không làm gì.
"""
import importlib

import streamlit as st

# mã dự án trong file CSV -> (tên module, tiêu đề hiển thị)
DEMOS = {
    "PRJ002": ("lab7_weather", "Demo: Hải Phòng - Bản đồ và thời tiết"),
    "PRJ003": ("lab8_ml", "Demo: Dự đoán giá nhà (Kaggle House Price)"),
}


def has_demo(project_id) -> bool:
    return str(project_id).strip().upper() in DEMOS


def render_demo(project_id):
    key = str(project_id).strip().upper()
    if key not in DEMOS:
        return
    module_name, title = DEMOS[key]
    st.divider()
    st.subheader(title)
    try:
        importlib.import_module(module_name).render(embedded=True)
    except Exception as e:  # không để lỗi demo làm hỏng cả trang CV
        st.error(f"Không mở được bản demo: {e}")

"""Phần 3 - Lọc dự án theo công nghệ + biểu đồ dự án có Tooltip."""
import plotly.graph_objects as go
import streamlit as st

import config
from data_loader import load_projects


def _open(pid: str):
    st.session_state["selected_project"] = pid
    st.session_state["toast_msg"] = f"Đã chọn {pid}. Mở tab “4. Chi tiết dự án” để xem."


def apply_filters(df, sel):
    """Giữa các nhóm điều kiện: AND. Trong một nhóm: OR."""
    out = df
    for col, values in sel.items():
        if values:
            out = out[out[col].apply(lambda xs: any(v in xs for v in values))]
    return out


def build_project_chart(df):
    fig = go.Figure(go.Bar(
        x=df["project_id"], y=df["all_tech"].apply(len),
        customdata=df[["name", "tech_txt", "methods_txt", "rows_txt"]].values,
        marker_color="#2E75B6",
        hovertemplate=("<b>%{customdata[0]}</b><br>Công nghệ: %{customdata[1]}<br>"
                       "Số công nghệ: %{y}<br>Phương pháp: %{customdata[2]}<br>"
                       "Số bản ghi: %{customdata[3]}<extra></extra>"),
    ))
    fig.update_layout(height=320, xaxis_title="Dự án", yaxis_title="Số công nghệ sử dụng",
                      margin=dict(l=10, r=10, t=30, b=10), hoverlabel=dict(align="left"))
    return fig


def render():
    st.header("3. Lọc dự án theo công nghệ")
    projects = load_projects()
    show_all = st.checkbox("Hiển thị tất cả dự án", value=False, key="show_all")
    c1, c2, c3, c4 = st.columns(4)
    sel = {
        "languages": c1.multiselect("Ngôn ngữ", config.LANGUAGES, disabled=show_all, key="f_lang"),
        "tools": c2.multiselect("Công cụ", config.TOOLS, disabled=show_all, key="f_tools"),
        "methods": c3.multiselect("Phương pháp", config.METHODS, disabled=show_all, key="f_methods"),
        "data_type": c4.multiselect("Loại dữ liệu", config.DATA_TYPES, disabled=show_all, key="f_dtype"),
    }
    result = projects if show_all else apply_filters(projects, sel)
    st.metric("Số dự án sau khi lọc", f"{len(result)} / {len(projects)}")
    if st.session_state.get("toast_msg"):
        st.toast(st.session_state.pop("toast_msg"))
    if result.empty:
        st.warning("Không có dự án nào khớp bộ lọc.")
        return

    chart_df = result.copy()
    chart_df["tech_txt"] = chart_df["all_tech"].apply(lambda x: ", ".join(x) or "-")
    chart_df["methods_txt"] = chart_df["methods"].apply(lambda x: ", ".join(x) or "-")
    chart_df["rows_txt"] = chart_df["rows"].apply(lambda x: f"{int(x):,}" if x else "Chưa cập nhật")
    st.plotly_chart(build_project_chart(chart_df), use_container_width=True)

    cols = st.columns(2)
    for i, (_, p) in enumerate(result.iterrows()):
        with cols[i % 2].container(border=True):
            st.subheader(p["name"])
            st.caption(f"{p['project_id']} · {p['category'] or 'Data project'}")
            st.write(p["problem"])
            st.write("**Dataset:** " + str(p["source"]))
            rows = f"{int(p['rows']):,}" if p["rows"] else "?"
            ncols = int(p["cols"]) if p["cols"] else "?"
            st.write(f"**Quy mô:** {rows} bản ghi · {ncols} thuộc tính")
            st.write("**Công nghệ:** " + (", ".join(p["all_tech"]) or "-"))
            st.write("**Phương pháp:** " + ", ".join(p["methods"]))
            st.write("**Kết quả:** " + p["results"])
            st.button("Xem chi tiết", key=f"open_{p['project_id']}", on_click=_open, args=(p["project_id"],))

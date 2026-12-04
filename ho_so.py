"""Hồ sơ cá nhân: 3 tab con Giới thiệu / Học vấn / Chứng chỉ.

Dữ liệu đọc từ profile_tran_dinh_dat.csv. Ngoài các cột đã có, bạn có thể thêm (không bắt buộc):
  birth_date  (vd 15/07/2000)    phone (vd 09xxxxxxxx)    avatar (tên file ảnh, mặc định avatar_tran_dinh_dat.jpg)
Cột nào thiếu sẽ hiện "Chưa cập nhật".
"""
from pathlib import Path

import pandas as pd
import streamlit as st

import dashboard
from data_loader import load_profile

ROOT = Path(__file__).resolve().parent
DEFAULT_AVATAR = "avatar_tran_dinh_dat.jpg"
NA = "Chưa cập nhật"

# Giá trị dùng khi profile_tran_dinh_dat.csv chưa có cột tương ứng (nếu CSV có cột thì ưu tiên CSV)
FALLBACK = {"birth_date": "19/04/2006", "phone": "0962957714"}


def _get(p: dict, key: str, default: str = NA) -> str:
    v = str(p.get(key, "") or "").strip()
    if v == "" or v.lower() == "nan":
        v = FALLBACK.get(key, "")
    return default if v == "" else v


def _initials(name: str) -> str:
    parts = name.split()
    return (parts[0][0] + parts[-1][0]).upper() if len(parts) > 1 else name[:2].upper()


# --------------------------------------------------------------------
def _tab_intro(p: dict):
    show_contact = st.toggle("Hiển thị thông tin liên hệ", value=True, key="show_contact")
    g = dashboard.load_grades()
    school = g["school"].iloc[0].replace("Trường ", "") if len(g) else ""
    major = g["major"].iloc[0] if len(g) else "Xử lý dữ liệu"

    col_img, col_info = st.columns([1, 1.6], gap="large")
    with col_img:
        avatar = ROOT / (_get(p, "avatar", DEFAULT_AVATAR))
        if avatar.exists():
            st.image(str(avatar), use_container_width=True)
        else:
            st.markdown(
                f"<div style='width:100%;aspect-ratio:3/4;border-radius:12px;background:#4f46e5;color:#fff;"
                f"display:flex;align-items:center;justify-content:center;font-size:64px;font-weight:800'>"
                f"{_initials(_get(p, 'full_name', 'TĐ'))}</div>", unsafe_allow_html=True)

    with col_info:
        st.markdown(f"## {_get(p, 'full_name')}")
        st.markdown(f"**{_get(p, 'job_title', 'Data Analyst Intern')}**")
        st.markdown(f"🎓 Sinh viên ngành **{major}** · {school}")
        st.write("")
        st.markdown(f"🎂 **Ngày sinh:** {_get(p, 'birth_date')}")
        if show_contact:
            st.markdown(f"📞 **Điện thoại:** {_get(p, 'phone')}")
            email = _get(p, "email")
            st.markdown(f"✉️ **Email:** " + (f"[{email}](mailto:{email})" if email != NA else NA))
            st.markdown(f"📍 **Địa chỉ:** {_get(p, 'address')}")
        else:
            st.caption("🔒 Thông tin liên hệ đang được ẩn.")
        st.write("")
        for label, key in [("GitHub", "github_url"), ("LinkedIn", "linkedin_url"),
                           ("Facebook", "facebook_url"), ("Portfolio", "portfolio_url")]:
            url = _get(p, key, "")
            if url:
                st.link_button(label, url, use_container_width=True)

    st.markdown("**Giới thiệu bản thân**")
    st.write(_get(p, "about_me"))
    st.markdown("**Mục tiêu nghề nghiệp**")
    st.write(_get(p, "career_objective"))


# --------------------------------------------------------------------
def _tab_education():
    g = dashboard.load_grades()
    if g.empty:
        st.info("Chưa có dữ liệu học vấn.")
        return
    first = g.iloc[0]
    st.markdown(f"### 🎓 {first['school']}")
    st.write(f"**Ngành:** {first['major']} · **Bậc:** {first['degree']} · **Năm nhập học:** {first['start_date']} · **Trạng thái:** Đang theo học")

    graded = g[g["graded"]]
    m = st.columns(4)
    m[0].metric("Điểm TB (hệ 10)", f"{dashboard.wavg(graded):.2f}")
    m[1].metric("Số môn đã có điểm", len(graded))
    m[2].metric("Số môn đang học / chưa có điểm", int((~g["graded"]).sum()))
    m[3].metric("Tổng số môn trong chương trình", len(g))

    order = dashboard.sem_order(g) + (["Chưa xác định"] if (g["semester"] == "Chưa xác định").any() else [])
    st.markdown("#### Kết quả theo học kỳ")
    for sem in order:
        d = g[g["semester"] == sem]
        dg = d[d["graded"]]
        title = f"{sem}  ·  " + (f"ĐTB {dashboard.wavg(dg):.2f}" if len(dg) else "chưa có điểm") + f"  ·  {len(d)} môn"
        with st.expander(title, expanded=(sem == order[-1] if order[-1] != "Chưa xác định" else False)):
            show = d[["subject_name", "score", "status"]].rename(
                columns={"subject_name": "Môn học", "score": "Điểm", "status": "Kết quả"})
            st.dataframe(show, use_container_width=True, hide_index=True)


# --------------------------------------------------------------------
def _tab_certs():
    c = dashboard.load_certs()
    if c.empty:
        st.info("Chưa có chứng chỉ. Điền file certificates_tran_dinh_dat.csv (cert_name, field, issuer, year, status).")
        return
    m = st.columns(3)
    m[0].metric("Tổng số chứng chỉ", len(c))
    m[1].metric("Đã đạt", int((c["status"] == "Đã đạt").sum()))
    m[2].metric("Đang theo học", int((c["status"] == "Đang học").sum()))
    cols = st.columns(2)
    for i, (_, r) in enumerate(c.iterrows()):
        with cols[i % 2].container(border=True):
            badge = "✅ Đã đạt" if r["status"] == "Đã đạt" else "📘 Đang học"
            st.markdown(f"**{r['cert_name']}**")
            st.caption(f"{r['issuer']} · {r['year']} · {r['field']}")
            st.write(badge)
            url = str(r.get("url", "") or "").strip() if "url" in c.columns else ""
            if url:
                st.link_button("Xem chứng chỉ", url)


# --------------------------------------------------------------------
def render():
    st.header("👤 Hồ sơ cá nhân")
    p = load_profile()
    t1, t2, t3 = st.tabs(["Giới thiệu", "Học vấn", "Chứng chỉ"])
    with t1:
        _tab_intro(p)
    with t2:
        _tab_education()
    with t3:
        _tab_certs()

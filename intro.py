"""Phần 0 - Banner giới thiệu bản thân + tab Giới thiệu (đọc từ profile_tran_dinh_dat.csv)."""
import html
from pathlib import Path

import pandas as pd
import streamlit as st

from data_loader import DATA_DIR, load_profile, load_skills

ROOT = Path(__file__).resolve().parent

BANNER_CSS = """
<style>
.hero{background:linear-gradient(120deg,#4f46e5 0%,#7c3aed 55%,#c026a3 100%);
 border-radius:20px;padding:28px 34px;display:flex;gap:28px;align-items:center;color:#fff;margin-bottom:18px;flex-wrap:wrap}
.hero-avatar{width:130px;height:130px;min-width:130px;border-radius:50%;background:rgba(255,255,255,.22);
 border:4px solid rgba(255,255,255,.65);display:flex;align-items:center;justify-content:center;
 font-size:46px;font-weight:800;letter-spacing:1px}
.hero-hello{font-size:16px;font-weight:700;color:#e9d5ff;margin-bottom:2px}
.hero-name{font-size:42px;font-weight:800;line-height:1.15;margin:0;text-transform:uppercase}
.hero-title{font-size:19px;font-weight:700;margin:8px 0}
.hero-edu{font-size:15px;opacity:.95;margin-bottom:14px}
.pill{display:inline-block;background:rgba(255,255,255,.18);border:1px solid rgba(255,255,255,.4);
 border-radius:999px;padding:6px 16px;margin:4px 8px 4px 0;font-size:14px;color:#fff;text-decoration:none}
a.pill:hover{background:rgba(255,255,255,.3)}
</style>
"""


def _education_summary():
    path = DATA_DIR / "education_tran_dinh_dat.csv"
    if not path.exists():
        return None
    df = pd.read_csv(path, encoding="utf-8-sig")
    row = df.iloc[0]
    gpa = pd.to_numeric(df["gpa"], errors="coerce").dropna()
    return {"school": row["school"], "major": row["major"], "degree": row["degree"],
            "start": row["start_date"], "avg_gpa": round(gpa.mean(), 2) if len(gpa) else None,
            "subjects": len(gpa)}


def _initials(name: str) -> str:
    parts = name.split()
    return (parts[0][0] + parts[-1][0]).upper() if len(parts) > 1 else name[:2].upper()


def render_banner():
    """Gọi ở đầu trang (trước st.tabs)."""
    p = load_profile()
    edu = _education_summary()
    e = lambda s: html.escape(str(s))

    edu_line = ""
    if edu:
        parts = [edu["school"].replace("Trường Cao đẳng ", ""), f"{edu['degree']} {edu['major']}"]
        if edu["avg_gpa"]:
            parts.append(f"GPA TB {edu['avg_gpa']}/10")
        parts.append("Đang theo học")
        edu_line = "🎓 " + " · ".join(parts)

    pills = [f"✉️ {e(p['email'])}", f"📍 {e(p['address'])}"]
    pills_html = "".join(f"<span class='pill'>{x}</span>" for x in pills if x)
    for label, key in [("GitHub", "github_url"), ("LinkedIn", "linkedin_url"),
                       ("Facebook", "facebook_url"), ("Portfolio", "portfolio_url")]:
        if p[key]:
            pills_html += f"<a class='pill' href='{e(p[key])}' target='_blank'>🔗 {label}</a>"

    st.markdown(
        BANNER_CSS
        + f"""<div class="hero">
  <div class="hero-avatar">{e(_initials(p['full_name']))}</div>
  <div>
    <div class="hero-hello">Xin chào! 👋 Mình là</div>
    <h1 class="hero-name">{e(p['full_name'])}</h1>
    <div class="hero-title">{e(p['job_title'])} | Sinh viên ngành Xử lý dữ liệu</div>
    <div class="hero-edu">{e(edu_line)}</div>
    <div>{pills_html}</div>
  </div>
</div>""",
        unsafe_allow_html=True,
    )


def render():
    """Nội dung tab Giới thiệu."""
    p = load_profile()
    skills = load_skills()
    st.markdown("#### 👤 Về mình")
    st.write(p["about_me"])
    st.info("🎯 **Mục tiêu nghề nghiệp:** " + p["career_objective"])

    edu = _education_summary()
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Số kỹ năng", len(skills))
    m2.metric("Số dự án", skills["projects"].str.split(", ").explode().nunique())
    if edu:
        m3.metric("Điểm TB các môn", edu["avg_gpa"])
        m4.metric("Số môn đã có điểm", edu["subjects"])

    st.markdown("#### 🛠️ Kỹ năng nổi bật")
    top = skills.sort_values("proficiency", ascending=False).head(5)
    st.write("  ".join(f"`{n}`" for n in top["skill_name"]))

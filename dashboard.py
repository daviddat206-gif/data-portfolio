"""Phần 5-9 - Dashboard KPI, kết quả học tập, phát triển kỹ năng, năng lực nổi bật, chứng chỉ & dự án.

Dữ liệu lấy từ:
  - education_tran_dinh_dat.csv        (điểm các môn)       -> có sẵn
  - skill_project_long.csv + config.py (kỹ năng, dự án)      -> có sẵn
  - certificates_tran_dinh_dat.csv     (chứng chỉ)           -> file MỚI, bạn điền
  - goals_tran_dinh_dat.csv            (mục tiêu)            -> file MỚI, bạn điền
  - project_status_tran_dinh_dat.csv   (trạng thái, ngày DA) -> file MỚI, bạn điền
  - skill_history_tran_dinh_dat.csv    (kỹ năng theo kỳ)     -> TÙY CHỌN; nếu không có sẽ tự ước tính
"""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import config
from data_loader import DATA_DIR, load_projects, load_skill_rows, load_skills

DEFAULT_CREDITS = 3      # CSV chưa có cột tín chỉ -> mặc định 3 tín chỉ/môn (sửa CREDIT_OVERRIDE nếu môn khác)
CREDIT_OVERRIDE = {}     # ví dụ {"Giáo dục thể chất": 2, "Pháp luật": 2}
PASS_SCORE, GOOD_SCORE = 5.0, 8.0


# ====================================================================
# ĐỌC DỮ LIỆU
# ====================================================================
@st.cache_data
def load_grades() -> pd.DataFrame:
    df = pd.read_csv(DATA_DIR / "education_tran_dinh_dat.csv", encoding="utf-8-sig")
    df["score"] = pd.to_numeric(df["gpa"], errors="coerce")
    df["credits"] = df["subject_name"].map(CREDIT_OVERRIDE).fillna(DEFAULT_CREDITS)
    df["year"] = df["semester"].str.extract(r"(\d{4})")[0]
    df["graded"] = df["score"].notna()
    df["status"] = np.where(~df["graded"], "Đang học / chưa có điểm",
                            np.where(df["score"] >= PASS_SCORE, "Đạt", "Chưa đạt"))
    df["good"] = df["score"] >= GOOD_SCORE
    return df


def sem_order(df: pd.DataFrame) -> list:
    """Thứ tự học kỳ theo thứ tự xuất hiện trong CSV (bỏ 'Chưa xác định')."""
    return [s for s in df["semester"].drop_duplicates() if s != "Chưa xác định"]


def to4(x: float) -> float:
    for th, v in [(8.5, 4.0), (8.0, 3.5), (7.0, 3.0), (6.5, 2.5), (5.5, 2.0), (5.0, 1.5), (4.0, 1.0)]:
        if x >= th:
            return v
    return 0.0


def wavg(df: pd.DataFrame, col: str = "score") -> float:
    return float((df[col] * df["credits"]).sum() / df["credits"].sum()) if len(df) else 0.0


def gpa4(df: pd.DataFrame) -> float:
    return float((df["score"].map(to4) * df["credits"]).sum() / df["credits"].sum()) if len(df) else 0.0


def _read_optional(name: str, cols: list) -> pd.DataFrame:
    p = DATA_DIR / name
    if not p.exists():
        return pd.DataFrame(columns=cols)
    return pd.read_csv(p, encoding="utf-8-sig").fillna("")


@st.cache_data
def load_certs() -> pd.DataFrame:
    return _read_optional("certificates_tran_dinh_dat.csv", ["cert_name", "field", "issuer", "year", "status"])


@st.cache_data
def load_goals() -> pd.DataFrame:
    df = _read_optional("goals_tran_dinh_dat.csv", ["goal", "type", "achieved"])
    if len(df):
        df["achieved"] = df["achieved"].astype(str).str.lower().isin(["1", "true", "yes", "x", "đạt"])
    return df


@st.cache_data
def load_project_table() -> pd.DataFrame:
    p = load_projects().copy()
    p["category"] = p["category"].replace("", "Khác")
    st_df = _read_optional("project_status_tran_dinh_dat.csv", ["project_id", "status", "start_date", "end_date"])
    p = p.merge(st_df, on="project_id", how="left")
    p["status"] = p["status"].replace("", np.nan).fillna("Chưa cập nhật")
    p["start_date"] = pd.to_datetime(p["start_date"], errors="coerce")
    p["end_date"] = pd.to_datetime(p["end_date"], errors="coerce")
    # dự phòng 1: cột start_date/end_date trong projects_tran_dinh_dat_cv.csv
    cv = pd.read_csv(DATA_DIR / "projects_tran_dinh_dat_cv.csv", encoding="utf-8-sig")
    cv_map = {r["project_id"]: (pd.to_datetime(r.get("start_date"), errors="coerce"), pd.to_datetime(r.get("end_date"), errors="coerce")) for _, r in cv.iterrows()}
    csv_of = {pid: info.get("csv_id") for pid, info in config.PROJECTS.items()}
    # dự phòng 2: ước tính từ skill_project_long.csv (ngày dùng kỹ năng gần nhất, lùi theo số tháng kinh nghiệm)
    sk = load_skill_rows().copy()
    sk["last"] = pd.to_datetime(sk["last_used_date"], errors="coerce")
    sk["start"] = sk["last"] - pd.to_timedelta(sk["experience_months"] * 30.4, unit="D")
    est = sk.groupby("project_id").agg(est_start=("start", "min"), est_end=("last", "max"))
    p["date_note"] = ""
    for i, r in p.iterrows():
        if pd.isna(r["start_date"]) or pd.isna(r["end_date"]):
            cs, ce = cv_map.get(csv_of.get(r["project_id"]), (pd.NaT, pd.NaT))
            if pd.notna(cs) and pd.notna(ce):
                p.at[i, "start_date"], p.at[i, "end_date"], p.at[i, "date_note"] = cs, ce, "từ CV"
            elif r["project_id"] in est.index:
                p.at[i, "start_date"], p.at[i, "end_date"] = est.loc[r["project_id"], "est_start"], est.loc[r["project_id"], "est_end"]
                p.at[i, "date_note"] = "ước tính"
    p["tech_str"] = p["all_tech"].map(lambda x: ", ".join(x))
    return p


@st.cache_data
def load_skill_history() -> pd.DataFrame:
    """Mức độ từng kỹ năng theo THÁNG (0-100).
    Có file skill_history_tran_dinh_dat.csv thì dùng; không thì ước tính:
    ngày bắt đầu = last_used_date - experience_months, mức độ tăng tuyến tính tới proficiency hiện tại."""
    p = DATA_DIR / "skill_history_tran_dinh_dat.csv"
    if p.exists():
        h = pd.read_csv(p, encoding="utf-8-sig")
        return h[["skill_name", "skill_category", "period", "level"]]
    s = load_skills().copy()
    s["last"] = pd.to_datetime(s["last_used_date"], errors="coerce")
    s["start"] = s["last"] - pd.to_timedelta(s["experience_months"] * 30.4, unit="D")
    s = s.dropna(subset=["last"])
    months = pd.period_range(s["start"].min().to_period("M"), s["last"].max().to_period("M"), freq="M")
    rows = []
    for _, r in s.iterrows():
        exp_days = max(r["experience_months"] * 30.4, 1)
        for m in months:
            t = min(m.end_time, r["last"])
            frac = float(np.clip((t - r["start"]).days / exp_days, 0, 1))
            rows.append({"skill_name": r["skill_name"], "skill_category": r["skill_category"],
                         "period": str(m), "level": round(r["proficiency"] * frac, 1)})
    return pd.DataFrame(rows)


# ====================================================================
# BỘ LỌC SIDEBAR  (gọi 1 lần trong app.py, trước st.tabs)
# ====================================================================
def sidebar_filters() -> dict:
    g = load_grades()
    sems_all = [s for s in sem_order(g) if g.loc[g["semester"] == s, "graded"].any()]
    years = sorted({s.split()[-1] for s in sems_all})
    st.sidebar.header("🔎 Bộ lọc dashboard")
    sel_years = st.sidebar.multiselect("Năm học", years, default=years)
    sem_opts = [s for s in sems_all if s.split()[-1] in sel_years]
    sel_sems = st.sidebar.multiselect("Học kỳ", sem_opts, default=sem_opts)

    skills = load_skills()
    groups = sorted(skills["skill_category"].unique())
    sel_groups = st.sidebar.multiselect("Nhóm kỹ năng", groups, default=groups)
    months_all = sorted(load_skill_history()["period"].unique())
    if len(months_all) >= 2:
        sk_range = st.sidebar.select_slider("Khoảng thời gian theo dõi kỹ năng (tháng)", options=months_all, value=(months_all[0], months_all[-1]))
    else:
        sk_range = (months_all[0], months_all[0]) if months_all else ("", "")

    p = load_project_table()
    cats = sorted(p["category"].unique())
    sel_cats = st.sidebar.multiselect("Lĩnh vực dự án", cats, default=cats)
    techs = sorted({t for lst in p["all_tech"] for t in lst})
    sel_tech = st.sidebar.multiselect("Công nghệ dự án", techs, default=[])
    dr = None
    if p["start_date"].notna().any():
        lo, hi = p["start_date"].min().date(), p["end_date"].max().date()
        dr = st.sidebar.date_input("Khoảng thời gian dự án", value=(lo, hi), min_value=lo, max_value=hi)
    return {"sems": sel_sems, "groups": sel_groups, "sk_range": sk_range, "cats": sel_cats, "tech": sel_tech, "dates": dr, "months_all": months_all}


def _filter_projects(f: dict) -> pd.DataFrame:
    p = load_project_table()
    p = p[p["category"].isin(f["cats"])]
    if f["tech"]:
        p = p[p["all_tech"].map(lambda l: any(t in f["tech"] for t in l))]
    d = f["dates"]
    if d is not None and isinstance(d, (tuple, list)) and len(d) == 2:
        d0, d1 = pd.to_datetime(d[0]), pd.to_datetime(d[1])
        has = p["start_date"].notna() & p["end_date"].notna()
        p = p[~has | ((p["start_date"] <= d1) & (p["end_date"] >= d0))]
    return p


def _card(col, icon, color, title, value, desc):
    col.markdown(
        f"""<div style="border-left:6px solid {color};background:{color}1a;padding:14px 16px;border-radius:10px;min-height:128px">
        <div style="font-size:13px;opacity:.8">{icon} {title}</div>
        <div style="font-size:30px;font-weight:700;color:{color};line-height:1.3">{value}</div>
        <div style="font-size:12px;opacity:.75">{desc}</div></div>""",
        unsafe_allow_html=True,
    )


# ====================================================================
# 5. KPI CÁ NHÂN
# ====================================================================
def render_kpi(f: dict):
    st.header("5. KPI cá nhân")
    g = load_grades()
    gf = g[g["graded"] & g["semester"].isin(f["sems"])]
    skills = load_skills()
    skills = skills[skills["skill_category"].isin(f["groups"])]
    p = _filter_projects(f)
    certs = load_certs()
    goals = load_goals()
    done = certs[certs["status"] == "Đã đạt"] if len(certs) else certs
    credits_done = int(gf.loc[gf["status"] == "Đạt", "credits"].sum())
    goal_rate = goals["achieved"].mean() * 100 if len(goals) else 0

    c = st.columns(3)
    _card(c[0], "🧠", "#2563eb", "Tổng số kỹ năng", len(skills), f"Thuộc {skills['skill_category'].nunique()} nhóm chuyên môn")
    _card(c[1], "🛠️", "#7c3aed", "Tổng số dự án", len(p), f"{int((p['status'] == 'Hoàn thành').sum())} hoàn thành · {int((p['status'] == 'Đang thực hiện').sum())} đang làm")
    _card(c[2], "📜", "#d97706", "Tổng số chứng chỉ", len(done), f"{len(certs) - len(done)} chứng chỉ đang theo học" if len(certs) else "Chưa có dữ liệu chứng chỉ")
    st.write("")
    c = st.columns(3)
    _card(c[0], "🎯", "#16a34a", "GPA tích lũy", f"{wavg(gf):.2f}/10", f"Quy đổi hệ 4: {gpa4(gf):.2f} (theo bộ lọc học kỳ)")
    _card(c[1], "📘", "#0891b2", "Số tín chỉ hoàn thành", credits_done, f"{len(gf)} môn đã có điểm (mặc định {DEFAULT_CREDITS} tín chỉ/môn)")
    _card(c[2], "🚩", "#dc2626", "Tỷ lệ hoàn thành mục tiêu", f"{goal_rate:.0f}%", f"{int(goals['achieved'].sum())}/{len(goals)} mục tiêu đã đạt" if len(goals) else "Chưa có dữ liệu mục tiêu")

    st.write("")
    if len(goals):
        gl = goals.groupby("type")["achieved"].agg(["sum", "count"]).reset_index()
        gl["Tỷ lệ (%)"] = (gl["sum"] / gl["count"] * 100).round(0)
        fig = px.bar(gl, x="Tỷ lệ (%)", y="type", orientation="h", text="Tỷ lệ (%)", range_x=[0, 100],
                     title="Tiến độ mục tiêu theo loại", labels={"type": "Loại mục tiêu"}, hover_data={"sum": True, "count": True})
        st.plotly_chart(fig, use_container_width=True)
        with st.expander("Danh sách mục tiêu"):
            st.dataframe(goals.assign(achieved=goals["achieved"].map({True: "✅ Đạt", False: "⏳ Chưa"})), use_container_width=True, hide_index=True)
    else:
        st.info("Điền file goals_tran_dinh_dat.csv để hiển thị tỷ lệ hoàn thành mục tiêu.")


# ====================================================================
# 6. KẾT QUẢ HỌC TẬP
# ====================================================================
def _sem_summary(gf: pd.DataFrame, order: list) -> pd.DataFrame:
    rows = []
    for s in order:
        d = gf[gf["semester"] == s]
        if d.empty:
            continue
        rows.append({"Học kỳ": s, "ĐTB (hệ 10)": round(wavg(d), 2), "GPA (hệ 4)": round(gpa4(d), 2),
                     "Tín chỉ đạt": int(d.loc[d["status"] == "Đạt", "credits"].sum()), "Số môn": len(d),
                     "Môn đạt": int((d["status"] == "Đạt").sum()), "Môn chưa đạt": int((d["status"] == "Chưa đạt").sum()),
                     "Tỷ lệ môn tốt (%)": round(d["good"].mean() * 100, 1)})
    return pd.DataFrame(rows)


def render_study(f: dict):
    st.header("6. Thống kê & đánh giá kết quả học tập")
    g = load_grades()
    order = sem_order(g)
    gf = g[g["graded"] & g["semester"].isin(f["sems"])]
    if gf.empty:
        st.warning("Không có dữ liệu cho học kỳ đã chọn (xem bộ lọc bên trái).")
        return
    summ = _sem_summary(gf, order)

    m = st.columns(4)
    m[0].metric("ĐTB tích lũy (hệ 10)", f"{wavg(gf):.2f}", help=f"GPA hệ 4: {gpa4(gf):.2f}")
    m[1].metric("Tín chỉ hoàn thành", int(gf.loc[gf["status"] == "Đạt", "credits"].sum()))
    m[2].metric("Môn đạt / chưa đạt", f"{int((gf['status'] == 'Đạt').sum())} / {int((gf['status'] == 'Chưa đạt').sum())}")
    m[3].metric(f"Tỷ lệ môn tốt (≥ {GOOD_SCORE})", f"{gf['good'].mean() * 100:.1f}%")

    c1, c2 = st.columns(2)
    fig = px.bar(summ, x="Học kỳ", y="ĐTB (hệ 10)", text="ĐTB (hệ 10)", color="ĐTB (hệ 10)", color_continuous_scale="Blues",
                 title="So sánh điểm trung bình giữa các học kỳ", hover_data=["GPA (hệ 4)", "Tín chỉ đạt", "Số môn"])
    fig.update_yaxes(range=[0, 10])
    c1.plotly_chart(fig, use_container_width=True)
    fig = px.line(summ, x="Học kỳ", y="ĐTB (hệ 10)", markers=True, title="Xu hướng điểm theo thời gian", hover_data=["GPA (hệ 4)", "Môn đạt"])
    fig.update_yaxes(range=[0, 10])
    c2.plotly_chart(fig, use_container_width=True)

    c1, c2 = st.columns(2)
    donut = gf.groupby("status").size().reset_index(name="Số môn")
    fig = px.pie(donut, names="status", values="Số môn", hole=0.55, title="Tỷ lệ môn đạt / chưa đạt",
                 color="status", color_discrete_map={"Đạt": "#16a34a", "Chưa đạt": "#dc2626"})
    c1.plotly_chart(fig, use_container_width=True)
    avg = gf.groupby("subject_name", as_index=False)["score"].mean().sort_values("score")
    fig = px.bar(avg, x="score", y="subject_name", orientation="h", color="score", color_continuous_scale="Viridis",
                 title="Điểm từng môn học", labels={"score": "Điểm", "subject_name": "Môn học"}, range_x=[0, 10])
    fig.update_layout(height=max(380, 22 * len(avg)))
    c2.plotly_chart(fig, use_container_width=True)

    # Heatmap môn x học kỳ
    hm = gf.pivot_table(index="subject_name", columns="semester", values="score", aggfunc="mean")
    hm = hm[[s for s in order if s in hm.columns]]
    first_sem = hm.notna().values.argmax(axis=1)
    hm = hm.iloc[np.argsort(first_sem, kind="stable")]
    fig = go.Figure(go.Heatmap(z=hm.values, x=hm.columns, y=hm.index, colorscale="RdYlGn", zmin=4, zmax=10,
                               hovertemplate="Học kỳ: %{x}<br>Môn: %{y}<br>Điểm: %{z}<extra></extra>", colorbar=dict(title="Điểm")))
    fig.update_layout(title="Heatmap điểm theo môn học và học kỳ", height=max(420, 22 * len(hm)))
    fig.update_yaxes(autorange="reversed")
    st.plotly_chart(fig, use_container_width=True)

    # So sánh hai học kỳ
    st.markdown("#### So sánh hai học kỳ")
    avail = [s for s in order if g.loc[(g["semester"] == s), "graded"].any()]
    if len(avail) >= 2:
        cc = st.columns(2)
        sa = cc[0].selectbox("Học kỳ A", avail, index=len(avail) - 2)
        sb = cc[1].selectbox("Học kỳ B", avail, index=len(avail) - 1)
        da, db = g[(g["semester"] == sa) & g["graded"]], g[(g["semester"] == sb) & g["graded"]]
        m = st.columns(4)
        m[0].metric(f"ĐTB {sb}", f"{wavg(db):.2f}", f"{wavg(db) - wavg(da):+.2f} so với {sa}")
        m[1].metric("GPA hệ 4", f"{gpa4(db):.2f}", f"{gpa4(db) - gpa4(da):+.2f}")
        m[2].metric("Tín chỉ đạt", int(db.loc[db['status'] == 'Đạt', 'credits'].sum()),
                    int(db.loc[db['status'] == 'Đạt', 'credits'].sum() - da.loc[da['status'] == 'Đạt', 'credits'].sum()))
        m[3].metric("Tỷ lệ môn tốt (%)", f"{db['good'].mean() * 100:.0f}", f"{(db['good'].mean() - da['good'].mean()) * 100:+.0f}")
        both = pd.concat([da, db])
        fig = px.bar(both, x="subject_name", y="score", color="semester", barmode="group", title=f"Điểm các môn: {sa} và {sb}",
                     labels={"subject_name": "Môn học", "score": "Điểm", "semester": "Học kỳ"})
        st.plotly_chart(fig, use_container_width=True)
    with st.expander("Bảng tổng hợp theo học kỳ"):
        st.dataframe(summ, use_container_width=True, hide_index=True)
    pending = g[~g["graded"]]
    if len(pending):
        with st.expander(f"Môn đang học / chưa có điểm ({len(pending)})"):
            st.dataframe(pending[["semester", "subject_name"]].rename(columns={"semester": "Học kỳ", "subject_name": "Môn học"}),
                         use_container_width=True, hide_index=True)


# ====================================================================
# 7. PHÁT TRIỂN KỸ NĂNG
# ====================================================================
def render_skills(f: dict):
    st.header("7. Phân tích mức độ phát triển kỹ năng")
    hist = load_skill_history()
    months_all = f["months_all"]
    a, b = f["sk_range"]
    rng = months_all[months_all.index(a): months_all.index(b) + 1] if a in months_all and b in months_all else months_all
    h = hist[hist["skill_category"].isin(f["groups"]) & hist["period"].isin(rng)]
    if h.empty:
        st.warning("Không có dữ liệu kỹ năng cho bộ lọc đã chọn.")
        return
    if not (DATA_DIR / "skill_history_tran_dinh_dat.csv").exists():
        st.caption("ℹ️ Diễn biến theo tháng đang được **ước tính** từ số tháng kinh nghiệm và điểm thành thạo hiện tại. "
                   "Thêm file skill_history_tran_dinh_dat.csv (skill_name, skill_category, period dạng 2026-10, level) để dùng số liệu thật.")
    first, last = rng[0], rng[-1]
    wide = h.pivot_table(index=["skill_category", "skill_name"], columns="period", values="level").reset_index()
    wide["now"] = wide[last]
    wide["gain"] = wide[last] - wide[first]

    top = wide.sort_values("gain", ascending=False).iloc[0]
    weak = wide.sort_values("now").iloc[0]
    skills = load_skills()
    skills = skills[skills["skill_category"].isin(f["groups"])]
    m = st.columns(3)
    m[0].metric("Tổng số kỹ năng", len(skills))
    m[1].metric("Tiến bộ nhiều nhất", top["skill_name"], f"{top['gain']:+.0f} điểm")
    m[2].metric("Cần cải thiện", weak["skill_name"], f"{weak['now']:.0f}/100", delta_color="off")

    c1, c2 = st.columns(2)
    cnt = skills.groupby("skill_category").size().reset_index(name="Số kỹ năng")
    fig = px.bar(cnt, x="skill_category", y="Số kỹ năng", text="Số kỹ năng", color="skill_category", title="Số lượng kỹ năng theo nhóm",
                 labels={"skill_category": "Nhóm"})
    fig.update_layout(showlegend=False)
    c1.plotly_chart(fig, use_container_width=True)

    grp = h.groupby(["skill_category", "period"], as_index=False)["level"].mean()
    fig = go.Figure()
    for s in dict.fromkeys([first, last]):
        d = grp[grp["period"] == s]
        fig.add_trace(go.Scatterpolar(r=list(d["level"]) + list(d["level"])[:1], theta=list(d["skill_category"]) + list(d["skill_category"])[:1],
                                      fill="toself", name=s, hovertemplate="%{theta}<br>%{r:.1f}/100<extra>" + s + "</extra>"))
    fig.update_layout(title="Radar: mức độ trung bình theo nhóm kỹ năng", polar=dict(radialaxis=dict(range=[0, 100])))
    c2.plotly_chart(fig, use_container_width=True)

    c1, c2 = st.columns(2)
    grp["period"] = pd.Categorical(grp["period"], categories=rng, ordered=True)
    fig = px.line(grp.sort_values("period"), x="period", y="level", color="skill_category", markers=True,
                  title="Phát triển các nhóm kỹ năng theo tháng", labels={"period": "Tháng", "level": "Mức độ", "skill_category": "Nhóm"})
    fig.update_yaxes(range=[0, 100])
    c1.plotly_chart(fig, use_container_width=True)
    opts = sorted(wide["skill_name"])
    pick = c2.multiselect("Chọn kỹ năng để theo dõi", opts, default=opts[:4])
    d = h[h["skill_name"].isin(pick)].copy()
    d["period"] = pd.Categorical(d["period"], categories=rng, ordered=True)
    fig = px.line(d.sort_values("period"), x="period", y="level", color="skill_name", markers=True,
                  title="Phát triển từng kỹ năng", labels={"period": "Tháng", "level": "Mức độ", "skill_name": "Kỹ năng"})
    fig.update_yaxes(range=[0, 100])
    c2.plotly_chart(fig, use_container_width=True)

    bar = wide.sort_values("now", ascending=False)
    fig = px.bar(bar, x="skill_name", y="now", color="skill_category", title=f"Mức độ sử dụng từng kỹ năng ({last})",
                 labels={"skill_name": "Kỹ năng", "now": "Mức độ (0-100)", "skill_category": "Nhóm"}, hover_data={"gain": ":+.0f"})
    fig.update_yaxes(range=[0, 100])
    st.plotly_chart(fig, use_container_width=True)

    gp = grp.pivot(index="skill_category", columns="period", values="level")
    gain = (gp[last] - gp[first]).sort_values(ascending=False)
    st.markdown(f"**Nhóm phát triển nhanh nhất ({first} → {last}):** {gain.index[0]} (+{gain.iloc[0]:.0f}) · "
                f"**chậm nhất:** {gain.index[-1]} (+{gain.iloc[-1]:.0f}).")
    st.info("Kỹ năng cần cải thiện (thấp nhất): " + ", ".join(wide.sort_values("now").head(3)["skill_name"]))


# ====================================================================
# 8. NĂNG LỰC NỔI BẬT (BONUS) - tự tính từ dữ liệu có sẵn
# ====================================================================
# kind: skill = TB mức thành thạo theo nhóm kỹ năng | grade = TB điểm (x10) các môn khớp regex | project = % dự án đã hoàn thiện hồ sơ
COMPETENCIES = {
    "Lập trình & xử lý dữ liệu": [("Thành thạo Programming + Data Processing", 0.5, "skill", ["Programming", "Data Processing"]),
                                  ("Điểm môn Python / NumPy / Pandas / lập trình", 0.5, "grade", "Python|NumPy|Pandas|lập trình")],
    "Phân tích & khai phá dữ liệu": [("Thành thạo Data Analysis", 0.5, "skill", ["Data Analysis"]),
                                     ("Điểm môn phân tích dữ liệu", 0.5, "grade", "Phân tích dữ liệu")],
    "Trực quan hóa dữ liệu": [("Thành thạo Data Visualization", 0.5, "skill", ["Data Visualization"]),
                              ("Điểm môn trực quan hóa / câu chuyện dữ liệu", 0.5, "grade", "Trực quan|Câu chuyện dữ liệu")],
    "Cơ sở dữ liệu & SQL": [("Thành thạo Database", 0.5, "skill", ["Database"]),
                            ("Điểm môn SQL / kho dữ liệu", 0.5, "grade", "SQL|Kho dữ liệu")],
    "Xây dựng mô hình Machine Learning": [("Thành thạo Machine Learning", 0.5, "skill", ["Machine Learning"]),
                                          ("Điểm môn Machine Learning", 0.5, "grade", "Machine Learning|Học máy")],
    "Nghiên cứu & giải quyết vấn đề": [("Điểm môn dự án / phân tích nâng cao", 0.6, "grade", "Dự án|nâng cao"),
                                       ("Mức hoàn thiện hồ sơ dự án", 0.4, "project", None)],
    "Làm việc nhóm & quản lý dự án": [("Điểm môn kỹ năng làm việc / khởi sự / dự án", 0.7, "grade", "Kỹ năng làm việc|phát triển bản thân|Khởi sự|Dự án"),
                                      ("Số dự án đã tham gia (tối đa 5)", 0.3, "projcount", None)],
}


def _criterion(kind, arg, skills, grades) -> float:
    if kind == "skill":
        d = skills[skills["skill_category"].isin(arg)]
        return float(d["proficiency"].mean()) if len(d) else np.nan
    if kind == "grade":
        d = grades[grades["graded"] & grades["subject_name"].str.contains(arg, case=False, regex=True)]
        return float(d["score"].mean() * 10) if len(d) else np.nan
    if kind == "project":
        n = len(config.PROJECTS)
        return sum(1 for v in config.PROJECTS.values() if v.get("results") not in (config.TODO, "", None)) / n * 100 if n else np.nan
    if kind == "projcount":
        return min(len(config.PROJECTS) / 5, 1) * 100
    return np.nan


def render_competency(f: dict):
    st.header("8. Năng lực nổi bật")
    skills, grades = load_skills(), load_grades()
    rows, scores = [], {}
    for grp, crits in COMPETENCIES.items():
        num = den = 0.0
        for name, w, kind, arg in crits:
            v = _criterion(kind, arg, skills, grades)
            rows.append({"Nhóm năng lực": grp, "Tiêu chí": name, "Trọng số": w, "Điểm (0-100)": None if np.isnan(v) else round(v, 1)})
            if not np.isnan(v):
                num += w * v
                den += w
        scores[grp] = num / den if den else np.nan
    crit_df = pd.DataFrame(rows)
    rank = pd.DataFrame({"Nhóm năng lực": list(scores), "Điểm tổng hợp": list(scores.values())})
    missing = rank[rank["Điểm tổng hợp"].isna()]["Nhóm năng lực"].tolist()
    rank = rank.dropna().sort_values("Điểm tổng hợp", ascending=False).reset_index(drop=True)
    rank["Điểm tổng hợp"] = rank["Điểm tổng hợp"].round(1)
    rank.insert(0, "Hạng", range(1, len(rank) + 1))

    st.caption("Điểm mỗi nhóm = trung bình có trọng số của các tiêu chí; tiêu chí nào chưa có dữ liệu thì bỏ qua và chia lại trọng số.")
    cols = st.columns(3)
    for i, medal in enumerate(["🥇", "🥈", "🥉"]):
        if i < len(rank):
            with cols[i], st.container(border=True, height=170):
                 st.caption(f"{medal} Top {i + 1}")
                 st.markdown(f"### {rank.loc[i, 'Nhóm năng lực']}")
                 st.markdown(f":gray[↑ {rank.loc[i, 'Điểm tổng hợp']:.1f}/100]")
    c1, c2 = st.columns(2)
    fig = px.bar(rank, x="Điểm tổng hợp", y="Nhóm năng lực", orientation="h", text="Điểm tổng hợp", color="Điểm tổng hợp",
                 color_continuous_scale="Tealgrn", title="Xếp hạng năng lực", hover_data=["Hạng"], range_x=[0, 100])
    fig.update_yaxes(autorange="reversed")
    c1.plotly_chart(fig, use_container_width=True)
    fig = px.line_polar(rank, r="Điểm tổng hợp", theta="Nhóm năng lực", line_close=True, range_r=[0, 100], title="Radar năng lực")
    fig.update_traces(fill="toself")
    c2.plotly_chart(fig, use_container_width=True)

    with st.expander("Tiêu chí đánh giá chi tiết"):
        st.dataframe(crit_df, use_container_width=True, hide_index=True)

    best = rank.head(3)["Nhóm năng lực"].tolist()
    worst = rank.tail(2)["Nhóm năng lực"].tolist()
    st.success("**Ưu điểm:** nổi bật ở " + ", ".join(best) + ".")
    msg = "**Cần cải thiện:** " + ", ".join(worst) + "."
    if missing:
        msg += " Chưa có dữ liệu để đánh giá: " + ", ".join(missing) + " (nên học thêm hoặc làm dự án ở mảng này)."
    st.warning(msg)


# ====================================================================
# 9. CHỨNG CHỈ & DỰ ÁN
# ====================================================================
def render_cert_project(f: dict):
    st.header("9. Thống kê chứng chỉ và dự án")
    certs = load_certs()
    st.subheader("Chứng chỉ")
    if certs.empty:
        st.info("Chưa có dữ liệu. Điền file certificates_tran_dinh_dat.csv (cert_name, field, issuer, year, status).")
    else:
        m = st.columns(3)
        m[0].metric("Đã đạt", int((certs["status"] == "Đã đạt").sum()))
        m[1].metric("Đang theo học", int((certs["status"] == "Đang học").sum()))
        m[2].metric("Số đơn vị cấp", certs["issuer"].nunique())
        c1, c2 = st.columns(2)
        c1.plotly_chart(px.pie(certs, names="field", hole=0.5, title="Cơ cấu chứng chỉ theo lĩnh vực"), use_container_width=True)
        by_year = certs.groupby(["year", "status"]).size().reset_index(name="Số lượng")
        fig = px.bar(by_year, x="year", y="Số lượng", color="status", text="Số lượng", title="Chứng chỉ theo năm", labels={"year": "Năm", "status": "Trạng thái"})
        fig.update_xaxes(type="category")
        c2.plotly_chart(fig, use_container_width=True)
        c1, c2 = st.columns(2)
        iss = certs.groupby("issuer").size().reset_index(name="Số lượng").sort_values("Số lượng")
        c1.plotly_chart(px.bar(iss, x="Số lượng", y="issuer", orientation="h", title="Chứng chỉ theo đơn vị cấp", labels={"issuer": "Đơn vị cấp"}), use_container_width=True)
        c2.dataframe(certs, use_container_width=True, hide_index=True)

    st.subheader("Dự án")
    p = _filter_projects(f)
    if p.empty:
        st.warning("Không có dự án phù hợp với bộ lọc.")
        return
    m = st.columns(3)
    m[0].metric("Tổng số dự án", len(p))
    m[1].metric("Hoàn thành", int((p["status"] == "Hoàn thành").sum()))
    dur = (p["end_date"] - p["start_date"]).dt.days.dropna()
    m[2].metric("Thời gian TB (ngày)", f"{dur.mean():.0f}" if len(dur) else "—")

    tech = p.explode("all_tech").rename(columns={"all_tech": "tech"})
    tcnt = tech.groupby("tech").size().reset_index(name="Số dự án").sort_values("Số dự án", ascending=False)
    c1, c2 = st.columns(2)
    c1.plotly_chart(px.bar(tcnt, x="tech", y="Số dự án", text="Số dự án", title="Số dự án theo công nghệ", labels={"tech": "Công nghệ"}), use_container_width=True)
    c2.plotly_chart(px.treemap(p.assign(n=1), path=["category", "name"], values="n", title="Phân bố dự án theo lĩnh vực"), use_container_width=True)

    c1, c2 = st.columns(2)
    stt = p.groupby("status").size().reset_index(name="Số dự án")
    c1.plotly_chart(px.pie(stt, names="status", values="Số dự án", hole=0.5, title="Dự án theo trạng thái"), use_container_width=True)
    dated = p.dropna(subset=["start_date", "end_date"])
    if len(dated):
        q = dated.assign(Quý=dated["start_date"].dt.to_period("Q").astype(str)).groupby("Quý").size().reset_index(name="Số dự án bắt đầu")
        c2.plotly_chart(px.bar(q, x="Quý", y="Số dự án bắt đầu", title="Dự án theo thời gian bắt đầu"), use_container_width=True)
        fig = px.timeline(dated, x_start="start_date", x_end="end_date", y="name", color="status", title="Timeline dự án",
                          hover_data={"category": True, "tech_str": True, "date_note": True}, labels={"name": "Dự án", "status": "Trạng thái", "category": "Lĩnh vực", "tech_str": "Công nghệ", "date_note": "Nguồn ngày"})
        fig.update_yaxes(autorange="reversed")
        st.plotly_chart(fig, use_container_width=True)
        if (dated["date_note"] == "ước tính").any():
            st.caption("ℹ️ Ngày dự án đang được **ước tính** từ ngày dùng kỹ năng trong skill_project_long.csv. Điền start_date/end_date thật vào project_status_tran_dinh_dat.csv để thay thế.")
    else:
        c2.info("Điền start_date / end_date trong project_status_tran_dinh_dat.csv để xem thống kê theo thời gian và timeline.")

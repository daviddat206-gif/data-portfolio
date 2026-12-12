from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

import config

DATA_DIR = Path(__file__).resolve().parent


@st.cache_data
def load_profile() -> dict:
    df = pd.read_csv(DATA_DIR / "profile_tran_dinh_dat.csv", encoding="utf-8-sig").fillna("")
    return df.iloc[0].to_dict()


@st.cache_data
def load_skill_rows() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "skill_project_long.csv", encoding="utf-8-sig")


@st.cache_data
def load_skills() -> pd.DataFrame:
    """Mỗi dòng = 1 kỹ năng, kèm số dự án, độ phủ và điểm thành thạo 0-100."""
    rows = load_skill_rows()
    total = rows["project_id"].nunique()
    df = (
        rows.groupby(["skill_id", "skill_name", "skill_category"], as_index=False)
        .agg(
            experience_months=("experience_months", "max"),
            last_used_date=("last_used_date", "max"),
            project_count=("project_id", "nunique"),
            projects=("project_id", lambda s: ", ".join(sorted(s.unique()))),
        )
    )
    df["coverage_pct"] = (df["project_count"] / total * 100).round(0)
    exp_score = np.minimum(df["experience_months"], config.EXP_CAP_MONTHS) / config.EXP_CAP_MONTHS * 100
    df["experience_score"] = exp_score.round(0)
    df["proficiency"] = (config.W_EXPERIENCE * exp_score + config.W_COVERAGE * df["coverage_pct"]).round(0)
    df["description"] = df["skill_name"].map(config.SKILL_DESC).fillna("")
    return df


@st.cache_data(ttl=60)  # tự làm mới sau 60 giây để sửa config.py là thấy ngay
def load_projects() -> pd.DataFrame:
    """Gộp: CSV CV + CSV kỹ năng (công nghệ) + config.PROJECTS (chi tiết)."""
    cv = pd.read_csv(DATA_DIR / "projects_tran_dinh_dat_cv.csv", encoding="utf-8-sig").fillna("")
    cv = cv.set_index("project_id")
    skills = load_skill_rows()
    out = []
    for pid, info in config.PROJECTS.items():
        sk = skills[skills["project_id"] == pid]["skill_name"].unique().tolist()
        languages, tools = [], []
        for s in sk:
            kind, label = config.SKILL_TO_FILTER.get(s, (None, None))
            if kind == "languages":
                languages.append(label)
            elif kind == "tools":
                tools.append(label)
        csv_row = cv.loc[info["csv_id"]] if info.get("csv_id") in cv.index else None
        name = csv_row["project_name"] if csv_row is not None else info.get("title", pid)
        desc = csv_row["description"] if csv_row is not None else info["problem"]
        ds = info["dataset"]
        out.append({
            "project_id": pid, "name": name,
            "category": csv_row["project_category"] if csv_row is not None else "",
            "description": desc, "problem": info["problem"],
            "source": ds["source"], "rows": ds["rows"], "cols": ds["cols"], "dtypes": ds["dtypes"],
            "languages": languages, "tools": tools,
            "methods": info["methods"], "data_type": info["data_type"], "all_tech": sk,
            "preprocessing": info["preprocessing"], "eda": info["eda"],
            "visuals": info["visuals"], "results": info["results"],
            "github": info["github"] or (csv_row["github_url"] if csv_row is not None else ""),
            "colab": info["colab"],
            "demo": csv_row["demo_url"] if csv_row is not None else "",
            "sample_csv": info["sample_csv"],
        })
    df = pd.DataFrame(out)
    # giữ nguyên số nguyên / None (tránh pandas đổi thành float NaN khi chỉ một số dự án có số dòng, số cột)
    df["rows"] = pd.Series([o["rows"] for o in out], dtype="object")
    df["cols"] = pd.Series([o["cols"] for o in out], dtype="object")
    return df

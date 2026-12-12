"""
lab7_weather.py - Trang "Lab 7 - Bản đồ và thời tiết Hải Phòng" cho CV online (Streamlit).

Dữ liệu: Open-Meteo API (miễn phí, không cần API key), 27 khu vực của Hải Phòng cũ và Hải Dương cũ,
lưu cache ra cache_haiphong/weather_daily.csv (tự làm mới sau 3 giờ).

Cần thêm vào requirements.txt:  requests
Để file này cùng thư mục với app.py (không cần thư mục con).
"""
import os
import time
from datetime import date

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

try:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
except NameError:
    BASE_DIR = os.getcwd()

CACHE_DIR = os.path.join(BASE_DIR, "cache_haiphong")
WEATHER_CSV = os.path.join(CACHE_DIR, "weather_daily.csv")
CACHE_TTL = 3 * 3600  # làm mới dữ liệu sau 3 giờ
PAST_DAYS = 30
FORECAST_DAYS = 7
API_URL = "https://api.open-meteo.com/v1/forecast"
DAILY_VARS = "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max"
REPO_URL = "https://github.com/daviddat206-gif/haiphong-weather"

AREAS = [
    # Hải Phòng cũ
    ("Hồng Bàng", "Hải Phòng cũ", 20.8626, 106.6500),
    ("Ngô Quyền", "Hải Phòng cũ", 20.8570, 106.7100),
    ("Lê Chân", "Hải Phòng cũ", 20.8440, 106.6800),
    ("Hải An", "Hải Phòng cũ", 20.8200, 106.7700),
    ("Kiến An", "Hải Phòng cũ", 20.8030, 106.6300),
    ("Đồ Sơn", "Hải Phòng cũ", 20.7150, 106.7900),
    ("Dương Kinh", "Hải Phòng cũ", 20.7900, 106.7200),
    ("Thủy Nguyên", "Hải Phòng cũ", 20.9400, 106.6800),
    ("An Dương", "Hải Phòng cũ", 20.8800, 106.5900),
    ("An Lão", "Hải Phòng cũ", 20.8000, 106.5500),
    ("Kiến Thụy", "Hải Phòng cũ", 20.7700, 106.6900),
    ("Tiên Lãng", "Hải Phòng cũ", 20.7000, 106.5800),
    ("Vĩnh Bảo", "Hải Phòng cũ", 20.6900, 106.4900),
    ("Cát Hải", "Hải Phòng cũ", 20.7900, 106.9500),
    ("Bạch Long Vĩ", "Hải Phòng cũ", 20.1300, 107.7200),
    # Hải Dương cũ
    ("TP Hải Dương", "Hải Dương cũ", 20.9400, 106.3300),
    ("Chí Linh", "Hải Dương cũ", 21.1400, 106.4100),
    ("Kinh Môn", "Hải Dương cũ", 21.0000, 106.5100),
    ("Nam Sách", "Hải Dương cũ", 21.0000, 106.3400),
    ("Kim Thành", "Hải Dương cũ", 20.9300, 106.5000),
    ("Thanh Hà", "Hải Dương cũ", 20.8800, 106.4200),
    ("Cẩm Giàng", "Hải Dương cũ", 20.9500, 106.2000),
    ("Bình Giang", "Hải Dương cũ", 20.8700, 106.1900),
    ("Gia Lộc", "Hải Dương cũ", 20.8500, 106.3000),
    ("Tứ Kỳ", "Hải Dương cũ", 20.8200, 106.4100),
    ("Ninh Giang", "Hải Dương cũ", 20.7500, 106.3100),
    ("Thanh Miện", "Hải Dương cũ", 20.7800, 106.2300),
]

WEATHER_CODES = {
    0: "Trời quang", 1: "Ít mây", 2: "Có mây", 3: "Nhiều mây",
    45: "Sương mù", 48: "Sương mù đóng băng",
    51: "Mưa phùn nhẹ", 53: "Mưa phùn", 55: "Mưa phùn dày",
    56: "Mưa phùn lạnh", 57: "Mưa phùn lạnh dày",
    61: "Mưa nhẹ", 63: "Mưa vừa", 65: "Mưa to",
    66: "Mưa lạnh nhẹ", 67: "Mưa lạnh to",
    71: "Tuyết nhẹ", 73: "Tuyết", 75: "Tuyết dày", 77: "Hạt tuyết",
    80: "Mưa rào nhẹ", 81: "Mưa rào", 82: "Mưa rào mạnh",
    85: "Mưa tuyết nhẹ", 86: "Mưa tuyết mạnh",
    95: "Dông", 96: "Dông kèm mưa đá nhẹ", 99: "Dông kèm mưa đá mạnh",
}

METRICS = {
    "Nhiệt độ cao nhất (°C)": ("temp_max", "RdYlBu_r"),
    "Nhiệt độ thấp nhất (°C)": ("temp_min", "RdYlBu_r"),
    "Lượng mưa (mm)": ("rain", "Blues"),
    "Gió tối đa (km/h)": ("wind_max", "Viridis"),
}



def fetch_weather() -> pd.DataFrame:
    """Gọi Open-Meteo cho toàn bộ khu vực (chia lô 10 điểm/lần)."""
    frames = []
    for i in range(0, len(AREAS), 10):
        chunk = AREAS[i:i + 10]
        params = {
            "latitude": ",".join(str(a[2]) for a in chunk),
            "longitude": ",".join(str(a[3]) for a in chunk),
            "daily": DAILY_VARS,
            "timezone": "Asia/Bangkok",
            "past_days": PAST_DAYS,
            "forecast_days": FORECAST_DAYS,
        }
        resp = requests.get(API_URL, params=params, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        if isinstance(data, dict):
            data = [data]
        for (name, group, lat, lon), d in zip(chunk, data):
            df = pd.DataFrame(d["daily"])
            df.insert(0, "area", name)
            df.insert(1, "group", group)
            df.insert(2, "lat", lat)
            df.insert(3, "lon", lon)
            frames.append(df)

    out = pd.concat(frames, ignore_index=True)
    out = out.rename(columns={
        "time": "date",
        "temperature_2m_max": "temp_max",
        "temperature_2m_min": "temp_min",
        "precipitation_sum": "rain",
        "wind_speed_10m_max": "wind_max",
    })
    return out



def ensure_weather_csv(force: bool = False):
    """Đảm bảo file CSV tồn tại và còn mới. Trả về (trạng thái, có_dữ_liệu)."""
    os.makedirs(CACHE_DIR, exist_ok=True)
    exists = os.path.exists(WEATHER_CSV)
    stale = exists and (time.time() - os.path.getmtime(WEATHER_CSV) > CACHE_TTL)
    if force or not exists or stale:
        try:
            fetch_weather().to_csv(WEATHER_CSV, index=False, encoding="utf-8-sig")
            return "Đã cập nhật dữ liệu mới từ Open-Meteo.", True
        except Exception as e:
            if exists:
                return f"Không tải được dữ liệu mới ({e}). Đang dùng dữ liệu cũ trong cache.", True
            return f"Không tải được dữ liệu thời tiết và chưa có file cache: {e}", False
    return "Đang dùng dữ liệu trong cache.", True


@st.cache_data(show_spinner=False)
def load_weather(mtime: float) -> pd.DataFrame:
    """mtime dùng làm khóa cache: file đổi thì dữ liệu được đọc lại."""
    df = pd.read_csv(WEATHER_CSV, encoding="utf-8-sig")
    df["date"] = pd.to_datetime(df["date"])
    df["weather_text"] = df["weather_code"].map(WEATHER_CODES).fillna("Không rõ")
    return df


def _map_figure(day_df, metric_col, metric_label, color_scale):
    day_df = day_df.assign(size=12)
    hover = {"group": True, "weather_text": True, "temp_max": ":.1f", "temp_min": ":.1f",
             "rain": ":.1f", "wind_max": ":.1f", "lat": False, "lon": False, "size": False}
    common = dict(lat="lat", lon="lon", color=metric_col, size="size", size_max=18, hover_name="area",
                  hover_data=hover, color_continuous_scale=color_scale, zoom=8.3,
                  center={"lat": 20.85, "lon": 106.55}, height=620, labels={metric_col: metric_label})
    if hasattr(px, "scatter_map"):
        fig = px.scatter_map(day_df, **common)
        fig.update_layout(map_style="open-street-map")
    else:
        fig = px.scatter_mapbox(day_df, **common)
        fig.update_layout(mapbox_style="open-street-map")
    fig.update_layout(margin=dict(l=0, r=0, t=0, b=0))
    return fig


def render(embedded=False):
    """embedded=True: dùng bên trong trang chi tiết dự án (không in tiêu đề lớn)."""
    # tiền tố key riêng cho từng nơi gọi, tránh trùng key khi render() chạy 2 lần trên cùng một trang
    kp = "lab7_emb" if embedded else "lab7"
    if not embedded:
        st.header("12. Lab 7 - Bản đồ và thời tiết Hải Phòng")
    st.caption(f"Dữ liệu: Open-Meteo API, 27 khu vực của Hải Phòng cũ và Hải Dương cũ. Mã nguồn: {REPO_URL}")

    top_l, top_r = st.columns([4, 1])
    if top_r.button("🔄 Làm mới dữ liệu", key=f"{kp}_refresh"):
        status, ok = ensure_weather_csv(force=True)
        load_weather.clear()
        st.session_state["lab7_status"] = status
    else:
        status, ok = ensure_weather_csv()
        status = st.session_state.get("lab7_status", status)
    top_l.caption(status)
    if not ok:
        st.error(status)
        return

    weather = load_weather(os.path.getmtime(WEATHER_CSV))

    f1, f2 = st.columns(2)
    groups = f1.multiselect("Khu vực hành chính", ["Hải Phòng cũ", "Hải Dương cũ"],
                            default=["Hải Phòng cũ", "Hải Dương cũ"], key=f"{kp}_groups")
    area_options = sorted(weather.loc[weather["group"].isin(groups), "area"].unique())
    selected_areas = f2.multiselect("Quận / huyện / thành phố", area_options, default=area_options,
                                    key=f"{kp}_areas_{'_'.join(groups)}")

    g1, g2 = st.columns(2)
    d_min, d_max = weather["date"].min().date(), weather["date"].max().date()
    today = min(max(date.today(), d_min), d_max)
    selected_date = g1.slider("Ngày xem trên bản đồ", min_value=d_min, max_value=d_max, value=today, key=f"{kp}_date")
    metric_label = g2.selectbox("Chỉ số hiển thị", list(METRICS.keys()), key=f"{kp}_metric")
    metric_col, color_scale = METRICS[metric_label]

    if not selected_areas:
        st.warning("Hãy chọn ít nhất một khu vực.")
        return

    filtered = weather[weather["area"].isin(selected_areas)]
    day_df = filtered[filtered["date"].dt.date == selected_date].copy()
    if day_df.empty:
        st.warning("Không có dữ liệu cho ngày này.")
        return

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Số khu vực", len(day_df))
    c2.metric("Nhiệt độ cao nhất TB", f"{day_df['temp_max'].mean():.1f} °C")
    c3.metric("Nhiệt độ thấp nhất TB", f"{day_df['temp_min'].mean():.1f} °C")
    c4.metric("Mưa trung bình", f"{day_df['rain'].mean():.1f} mm")

    tab_map, tab_trend, tab_data = st.tabs(["🗺️ Bản đồ", "📈 Xu hướng", "📋 Dữ liệu"])

    with tab_map:
        st.plotly_chart(_map_figure(day_df, metric_col, metric_label, color_scale), key=f"{kp}_map")
        st.caption(f"Thời tiết ngày {selected_date:%d/%m/%Y}")

    with tab_trend:
        trend_areas = st.multiselect("So sánh các khu vực", selected_areas, default=selected_areas[:3],
                                     key=f"{kp}_trend_{'_'.join(groups)}")
        if trend_areas:
            trend_df = filtered[filtered["area"].isin(trend_areas)]
            fig_line = px.line(trend_df, x="date", y=metric_col, color="area", markers=True,
                               labels={"date": "Ngày", metric_col: metric_label, "area": "Khu vực"},
                               title=f"{metric_label} theo ngày")
            st.plotly_chart(fig_line, key=f"{kp}_line")
            rain_df = trend_df.groupby("date", as_index=False)["rain"].mean()
            fig_rain = px.bar(rain_df, x="date", y="rain", labels={"date": "Ngày", "rain": "Mưa trung bình (mm)"},
                              title="Lượng mưa trung bình của các khu vực đã chọn")
            st.plotly_chart(fig_rain, key=f"{kp}_rain")
        else:
            st.info("Chọn ít nhất một khu vực để xem xu hướng.")

    with tab_data:
        show = day_df[["area", "group", "weather_text", "temp_max", "temp_min", "rain", "wind_max"]].rename(columns={
            "area": "Khu vực", "group": "Nhóm", "weather_text": "Thời tiết", "temp_max": "Nhiệt độ cao (°C)",
            "temp_min": "Nhiệt độ thấp (°C)", "rain": "Mưa (mm)", "wind_max": "Gió tối đa (km/h)"})
        st.dataframe(show.sort_values("Khu vực"), hide_index=True)
        st.download_button("⬇️ Tải toàn bộ dữ liệu (CSV)",
                           data=filtered.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig"),
                           file_name="weather_daily_haiphong.csv", mime="text/csv", key=f"{kp}_download")


if __name__ == "__main__":
    st.set_page_config(page_title="Lab 7 - Thời tiết Hải Phòng", layout="wide")
    render()

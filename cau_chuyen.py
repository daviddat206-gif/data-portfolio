"""Phần 10 - Câu chuyện dữ liệu (Data Storytelling): Thời tiết có làm thay đổi cuộc đua F1 không?"""
import pandas as pd
import plotly.express as px
import streamlit as st

BLUE = "#0068C9"


def _bar(df, x, y, title, ytitle, key, fmt="{:.1f}"):
    fig = px.bar(df, x=x, y=y, text=df[y].map(lambda v: fmt.format(v)), title=title,
                 color_discrete_sequence=[BLUE], labels={x: "", y: ytitle})
    fig.update_traces(textposition="outside")
    fig.update_layout(height=340, margin=dict(l=10, r=10, t=50, b=10), yaxis_range=[0, df[y].max() * 1.2])
    st.plotly_chart(fig, use_container_width=True, key=key)


def render_story():
    st.header("10. Câu chuyện dữ liệu: Thời tiết có làm thay đổi cuộc đua F1 không?")
    st.caption("Dữ liệu OpenF1 giai đoạn 2023-2026: 182.428 vòng đua, 47.726 lần đo thời tiết, 29.573 lần vào pit.")

    st.subheader("1. Câu hỏi")
    st.write(
        "Các đội F1 đầu tư hàng triệu đô vào xe và chiến lược, nhưng một cơn mưa có thể làm đảo lộn tất cả. "
        "Câu hỏi của dự án: **mưa xuất hiện thường xuyên đến mức nào, nó làm xe chậm đi bao nhiêu, "
        "và yếu tố thời tiết nào thật sự đáng để các đội lo?**"
    )

    st.subheader("2. Mưa hiếm, nhưng không hề hiếm ở một số chặng")
    c1, c2, c3 = st.columns(3)
    c1.metric("Lần đo có mưa", "4,1%", "1.961 / 47.726 lần đo", delta_color="off")
    c2.metric("Chặng đua có mưa", "41 / 86", "khoảng một nửa số chặng", delta_color="off")
    c3.metric("Chặng mưa nhiều nhất", "São Paulo 2024", "41,7% số lần đo", delta_color="off")
    rain = pd.DataFrame({
        "Chặng": ["São Paulo 2024", "Canada 2024", "Bỉ 2023", "Anh 2024", "Bỉ 2024", "Bỉ 2025"],
        "Tỷ lệ lần đo có mưa (%)": [41.7, 30.2, 30.0, 26.3, 23.1, 19.1],
    })
    _bar(rain, "Chặng", "Tỷ lệ lần đo có mưa (%)", "6 chặng có tỷ lệ mưa cao nhất",
         "Tỷ lệ lần đo có mưa (%)", "story_rain_race")
    st.write(
        "Tính chung, mưa chỉ chiếm khoảng 4% thời gian đo, nên dễ bị xem nhẹ. Nhưng gần một nửa số chặng "
        "từng có mưa, và Bỉ (Spa) xuất hiện ba mùa liên tiếp trong nhóm nhiều mưa nhất. "
        "**Rủi ro mưa tập trung ở vài đường đua cụ thể, không phân bố đều.**"
    )

    st.subheader("3. Khi mưa đến, cả mặt đường lẫn không khí đều đổi")
    cmp = pd.DataFrame({
        "Chỉ số": ["Nhiệt độ mặt đường (°C)", "Nhiệt độ mặt đường (°C)", "Độ ẩm (%)", "Độ ẩm (%)"],
        "Điều kiện": ["Khô", "Có mưa", "Khô", "Có mưa"],
        "Giá trị": [35.7, 23.2, 49.1, 75.1],
    })
    fig = px.bar(cmp, x="Chỉ số", y="Giá trị", color="Điều kiện", barmode="group", text="Giá trị",
                 color_discrete_map={"Khô": "#9DC9F5", "Có mưa": BLUE},
                 title="Trung bình khi trời khô và khi có mưa")
    fig.update_traces(textposition="outside")
    fig.update_layout(height=360, margin=dict(l=10, r=10, t=50, b=10), yaxis_range=[0, 95])
    st.plotly_chart(fig, use_container_width=True, key="story_rain_vs_dry")
    st.write(
        "Khi có mưa, mặt đường nguội đi khoảng **12,5 °C** (từ 35,7 xuống 23,2 °C) và độ ẩm tăng từ 49% lên 75%. "
        "Đây là lý do mưa không chỉ làm đường trơn mà còn đổi hẳn điều kiện bám của lốp."
    )

    st.subheader("4. Mưa làm xe chậm đi bao nhiêu?")
    c1, c2, c3 = st.columns(3)
    c1.metric("Vòng chậm hơn khi mưa", "+2,6%", "so với vòng khô cùng phiên", delta_color="off")
    c2.metric("Phiên có vòng mưa chậm hơn", "69%", "34 / 49 phiên có cả mưa và khô", delta_color="off")
    c3.metric("Tốc độ tại điểm đo (trung vị)", "289 km/h", "so với 298 km/h khi khô", delta_color="off")
    st.write(
        "Để so sánh công bằng giữa các đường đua khác nhau, mỗi vòng được quy về tỷ lệ so với "
        "**vòng khô trung vị của chính phiên đó**, rồi chỉ giữ 49 phiên có cả vòng mưa lẫn vòng khô. "
        "Kết quả: vòng mưa chậm hơn khoảng 2,6% và tốc độ giảm khoảng 9 km/h. "
        "Với một vòng đua dài 90 giây, đó là hơn 2 giây mỗi vòng, đủ để thay đổi thứ tự xuất phát hay chiến lược pit."
    )

    st.subheader("5. Một phát hiện bất ngờ: nhiệt độ không phải thủ phạm")
    st.write(
        "Trong các vòng khô, mình kiểm tra xem mặt đường nóng hay nguội có làm thời gian vòng đổi không. "
        "Hệ số tương quan chỉ khoảng **0,02**, gần như bằng không. "
        "Nghĩa là trong điều kiện khô, nhiệt độ mặt đường không giải thích được sự khác biệt về tốc độ. "
        "**Thời tiết ảnh hưởng đến cuộc đua chủ yếu qua việc có mưa hay không, chứ không qua chuyện nóng hay lạnh.**"
    )

    st.subheader("6. Một vòng đua phân bố thời gian thế nào?")
    sec = pd.DataFrame({"Sector": ["Sector 1", "Sector 2", "Sector 3"], "Tỷ trọng thời gian vòng (%)": [31.3, 38.4, 30.3]})
    _bar(sec, "Sector", "Tỷ trọng thời gian vòng (%)", "Tỷ trọng thời gian của từng sector",
         "Tỷ trọng (%)", "story_sector")
    st.write(
        "Sector 2 chiếm tỷ trọng lớn nhất (38,4%), nên đây là đoạn đáng theo dõi nhất khi phân tích nơi tay đua "
        "mất hoặc lấy lại thời gian."
    )

    st.subheader("7. Ý nghĩa và đề xuất")
    st.markdown(
        "- **Với đội đua:** chuẩn bị sẵn kịch bản lốp và pit stop cho các chặng có xác suất mưa cao như Spa, Interlagos, "
        "Montreal, Silverstone, thay vì lập kế hoạch như nhau cho mọi chặng.\n"
        "- **Với người xem dashboard:** nên xem cùng lúc thời gian vòng và trạng thái mưa, vì nhiệt độ một mình không giải thích được thành tích.\n"
        "- **Với dự án tiếp theo:** thêm dữ liệu loại lốp và safety car để tách riêng ảnh hưởng của mưa."
    )

    st.subheader("8. Hạn chế của phân tích")
    st.markdown(
        "- Cột mưa chỉ có hai giá trị (có / không), chưa phân biệt mưa nhỏ hay mưa to, nên mức chậm 2,6% là trung bình của nhiều cường độ.\n"
        "- Đã loại các vòng quá chậm (lệch hơn 20% so với trung vị phiên) và vòng ra khỏi pit để tránh nhiễu, nên ảnh hưởng thực của mưa có thể lớn hơn con số trên.\n"
        "- Mỗi vòng đua được ghép với bản ghi thời tiết gần nhất trong 10 phút của cùng phiên, nên có sai số về thời điểm.\n"
        "- Dữ liệu mùa 2026 mới có một phần mùa giải; cột thời gian pit tổng có nhiều giá trị nhiễu nên chưa dùng để kết luận."
    )

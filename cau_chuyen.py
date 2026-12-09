"""
cau_chuyen.py - Mục "10. Câu chuyện của tôi" cho CV online.
Để file này cùng thư mục với file chính trong repo (không cần thư mục con, không cần thêm thư viện).
Chỉ cần sửa các đoạn có dấu ✏️ trong STORY thành chuyện thật của bạn.
"""
import streamlit as st

# Các mốc có thật (lấy từ chứng chỉ và bài đã làm), sửa nếu cần
TIMELINE = [
    ("2025", "Bắt đầu học ngành Xử lý dữ liệu tại FPT Polytechnic"),
    ("09/2026", "Hoàn thành 2 khóa Business trên Udemy (Business Model Innovation, The Complete Business Plan Course)"),
    ("11/2026", "Hoàn thành 3 chứng chỉ về Data Warehouse (SQL Server, ETL, SSIS, SSAS, SSRS)"),
    ("12/2026", "Làm xong các lab Tableau, TabPy, API và đưa CV online lên Streamlit"),
]

STORY = [
    ("Mình là ai",
     "Mình là Đạt, đến từ Hải Dương, sinh viên ngành Xử lý dữ liệu tại FPT Polytechnic. "
     "Mình đang tìm cơ hội thực tập vị trí Data Analyst."),
    ("Vì sao mình chọn dữ liệu",
     "✏️ Viết 2-3 câu thật: điều gì đã đưa bạn đến với ngành này? Một khoảnh khắc, một người, hoặc một câu hỏi "
     "mà bạn từng muốn tìm câu trả lời bằng số liệu."),
    ("Mình đã học như thế nào",
     "Mình bắt đầu với Excel, SQL Server và Power BI, sau đó học Python và Pandas. Trong các bài lab, mình làm quen "
     "thêm với Tableau, TabPy, gọi API và học máy bằng scikit-learn. Điều mình thấy hữu ích nhất là mỗi bài lab đều "
     "bắt mình tự làm ra một sản phẩm nhìn thấy được, chứ không chỉ đọc lý thuyết."),
    ("Lần mình vấp nhiều nhất",
     "Khi làm app thời tiết Hải Phòng bằng Streamlit, mình dán code vào notebook Colab và gặp hết lỗi này đến lỗi khác: "
     "thiếu thư viện, thiếu file cache, rồi trang trắng khi mở qua tunnel. Mình mất cả buổi mới hiểu Streamlit là một "
     "ứng dụng web, phải chạy bằng lệnh streamlit run trên máy rồi mới đưa lên Streamlit Cloud để gửi link được. "
     "Từ lần đó mình tập đọc log lỗi kỹ hơn và không còn ngại những dòng chữ đỏ nữa."),
    ("Điều làm mình khác biệt",
     "✏️ Viết 1-2 câu về điều riêng của bạn (tính cách, sở thích, trải nghiệm ngoài lớp học) và cách nó giúp bạn "
     "làm việc với dữ liệu."),
    ("Mục tiêu của mình",
     "Trước mắt, mình muốn có vị trí thực tập Data Analyst để làm với dữ liệu thật và học cách biến con số thành "
     "đề xuất mà người khác dùng được. ✏️ Thêm mục tiêu 1-2 năm tới của bạn."),
]


def render_story():
    st.header("10. Câu chuyện của tôi")

    left, right = st.columns([1, 2], gap="large")
    with left:
        st.markdown("#### Hành trình")
        for when, what in TIMELINE:
            st.markdown(f"**{when}**  \n{what}")
    with right:
        for title, text in STORY:
            st.markdown(f"#### {title}")
            st.write(text)


if __name__ == "__main__":
    st.set_page_config(page_title="Câu chuyện - Trần Đình Đạt", layout="wide")
    render_story()

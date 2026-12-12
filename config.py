"""
CẤU HÌNH NỘI DUNG - chỉ cần sửa file này để cập nhật mô tả nhóm kỹ năng và chi tiết dự án.
Số liệu kỹ năng (tháng kinh nghiệm, dự án sử dụng) được đọc từ data/skill_project_long.csv.
"""

# ---------- 1. NHÓM KỸ NĂNG (khóa = skill_category trong CSV) ----------
GROUP_INFO = {
    "Data Analysis": {
        "icon": "📊",
        "desc": "Khám phá, tổng hợp và rút ra nhận định từ dữ liệu bằng bảng tính và thư viện phân tích.",
    },
    "Data Processing": {
        "icon": "🧹",
        "desc": "Làm sạch, chuẩn hóa và biến đổi dữ liệu thô thành dữ liệu sẵn sàng phân tích.",
    },
    "Data Visualization": {
        "icon": "📈",
        "desc": "Thiết kế dashboard và biểu đồ tương tác để kể câu chuyện từ dữ liệu.",
    },
    "Programming": {
        "icon": "💻",
        "desc": "Lập trình để tự động hóa xử lý và phân tích dữ liệu.",
    },
    "Database": {
        "icon": "🗄️",
        "desc": "Truy vấn và quản lý dữ liệu trong hệ quản trị cơ sở dữ liệu quan hệ.",
    },
}

# Mô tả từng kỹ năng (hiện trong Tooltip của Radar)
SKILL_DESC = {
    "Microsoft Excel": "Xử lý bảng tính, công thức, PivotTable phục vụ phân tích nhanh.",
    "SQL Server": "Viết truy vấn T-SQL để trích xuất và tổng hợp dữ liệu.",
    "Python": "Lập trình xử lý và phân tích dữ liệu.",
    "Pandas": "Thao tác DataFrame: lọc, nhóm, ghép bảng, tổng hợp.",
    "Power BI": "Xây dựng dashboard tương tác, đo lường bằng DAX.",
    "Tableau": "Tạo biểu đồ và dashboard trực quan trong Tableau.",
    "Data Cleaning": "Xử lý giá trị thiếu, trùng lặp, sai định dạng.",
    "Data Visualization": "Chọn đúng loại biểu đồ để truyền đạt thông tin.",
}

# ---------- 2. DỰ ÁN ----------
# project_id khớp cột project_id trong skill_project_long.csv.
# Công nghệ / ngôn ngữ / công cụ được TỰ SUY RA từ CSV kỹ năng; ở đây chỉ khai báo phần còn lại.
# Mục nào ghi "Chưa cập nhật" thì bạn điền thông tin thật của dự án vào.
TODO = "Chưa cập nhật"

PROJECTS = {
    "PRJ001": {
        "csv_id": "P001",  # lấy tên + mô tả từ projects_tran_dinh_dat_cv.csv
        "methods": ["Data Cleaning", "EDA"],
        "data_type": ["Structured Data", "Time Series"],
        "problem": "Phân tích hiệu suất đua xe Formula 1, chiến lược pit stop và ảnh hưởng của thời tiết.",
        "dataset": {"source": "OpenF1 API (openf1.org) - dữ liệu crawl giai đoạn 2023-2026, lưu dưới dạng Excel/CSV",
                    "rows": 276825,  # tổng 7 bảng: Laps 182.428; Weather 47.726; Pit Stop 29.573; Team Radio 16.880; Meetings 101; Sessions 95; Drivers 22
                    "cols": 104,     # tổng 7 bảng trong mô hình, gồm cả cột tính toán/chuẩn hóa
                    "dtypes": "Số (thời gian vòng, thời gian sector, tốc độ, thời gian pit stop, nhiệt độ, độ ẩm, áp suất, tốc độ gió), văn bản (tay đua, đội đua, chặng đua, quốc gia, đường đua), ngày giờ (thời điểm vòng đua, pit stop, đo thời tiết), logic (vòng xuất phát từ pit, trạng thái hủy chặng)"},
        "preprocessing": [
            "Nhập 7 bảng (Laps, Pit Stop, Weather, Team Radio, Drivers, Meetings, Sessions) từ file Excel/CSV vào Power Query",
            "Loại cột thừa (headshot_url, country_code, meeting_key, session_key), đổi tên cột sang tiếng Việt",
            "Chuẩn hóa kiểu dữ liệu số/ngày giờ theo locale en-US, tạo các cột chuẩn hóa thời gian vòng, sector và tốc độ",
            "Loại bản ghi trùng theo thời điểm đo ở bảng thời tiết, xử lý giá trị thiếu",
            "Tạo cột phân nhóm: nhóm độ ẩm, nhóm áp suất, hướng gió, phân khu vực tốc độ, năm/quý/tháng",
            "Xây dựng mô hình dữ liệu dạng Fact - Dimension và 56 measure DAX cho KPI: vòng nhanh nhất, tốc độ trung bình, thời gian pit stop, tỷ lệ % có mưa, tỷ trọng từng sector",
        ],
        "eda": ["Xu hướng hiệu suất (thời gian vòng, tốc độ) theo đội đua, tay đua và mùa giải 2023-2026",
                "Phân tích chiến lược pit stop: thời gian dừng và số lần vào pit theo chặng",
                "Tỷ trọng thời gian của từng sector trong một vòng đua",
                "Ảnh hưởng của thời tiết (nhiệt độ mặt đường, độ ẩm, áp suất, gió, mưa) đến thành tích",
                "Xác định chặng đua có rủi ro mưa cao nhất"],
        "visuals": [],  # ví dụ ["assets/prj001_dashboard.png"]
        "results": "Dashboard Power BI tương tác cho phép khám phá hiệu suất đội đua, tay đua, pit stop và thời tiết.",
        "github": "", "colab": "", "sample_csv": "",
    },
    "PRJ002": {
        "csv_id": "P002",  # lấy tên + mô tả + link demo từ projects_tran_dinh_dat_cv.csv
        "methods": ["Data Cleaning", "EDA"],
        "data_type": ["Structured Data", "Time Series"],
        "problem": "Theo dõi và so sánh thời tiết (nhiệt độ, lượng mưa, gió) của các khu vực thuộc Hải Phòng cũ và Hải Dương cũ theo từng ngày.",
        "dataset": {"source": "Open-Meteo API (api.open-meteo.com) - miễn phí, không cần API key",
                    "rows": 999,  # 27 khu vực x 37 ngày (30 ngày trước + 7 ngày dự báo)
                    "cols": 10,
                    "dtypes": "Số (nhiệt độ, mưa, gió, tọa độ), văn bản (khu vực, nhóm), ngày"},
        "preprocessing": [
            "Gọi API Open-Meteo theo lô (10 khu vực mỗi lần) rồi gộp thành một bảng",
            "Đổi tên cột, chuyển cột ngày về kiểu datetime",
            "Lưu cache ra CSV và tự làm mới sau 3 giờ",
            "Gắn mô tả thời tiết từ mã weather_code",
        ],
        "eda": [
            "So sánh nhiệt độ cao nhất, thấp nhất theo khu vực và theo ngày",
            "Xu hướng lượng mưa trung bình của các khu vực đã chọn",
            "Bản đồ phân bố chỉ số thời tiết theo ngày",
        ],
        "visuals": [],
        "results": "Ứng dụng Streamlit tương tác có bản đồ theo ngày và chỉ số, biểu đồ xu hướng, bảng dữ liệu và nút tải CSV; đã triển khai trên Streamlit Cloud.",
        "github": "https://github.com/daviddat206-gif/haiphong-weather", "colab": "", "sample_csv": "",
    },
    "PRJ003": {
        "csv_id": "P003",
        "methods": ["Data Cleaning", "EDA", "Machine Learning"],
        "data_type": ["Structured Data"],
        "problem": "Phân loại một căn nhà thuộc nhóm Giá cao hay Giá thấp (chia theo trung vị giá) từ diện tích, số phòng, tầng, vị trí và các thuộc tính khác.",
        "dataset": {"source": "Kaggle - House Price (juhibhojani/house-price)",
                    "rows": 187531, "cols": 21,  # theo mô tả trên Kaggle; kiểm tra lại bằng df.shape trong notebook
                    "dtypes": "Số (diện tích, giá, số phòng), văn bản (vị trí, tình trạng, nội thất); các cột dạng chữ như '42 Lac', '3 out of 10' được tách thành số"},
        "preprocessing": [
            "Đổi giá dạng Lac / Cr sang đơn vị lakh",
            "Tách diện tích (sqft, sqyrd, sqm), tầng, số phòng tắm, ban công, chỗ đỗ xe thành số",
            "Loại giá trị bất thường (diện tích 100-10.000 sqft, giá dưới phân vị 99%)",
            "Gộp vị trí hiếm vào nhóm Other, tạo nhãn Giá cao / Giá thấp theo trung vị giá",
            "Điền giá trị thiếu, mã hóa One-Hot và chuẩn hóa số cho Logistic Regression",
        ],
        "eda": [
            "Phân phối giá (thang log) và đường trung vị",
            "Quan hệ giữa diện tích và giá, giá theo tình trạng nội thất",
            "Ma trận tương quan giữa các biến số",
        ],
        "visuals": [],
        # TODO: sau khi chạy notebook, thêm số liệu thật (mô hình tốt nhất, Accuracy, F1) vào câu dưới
        "results": "So sánh Logistic Regression, Random Forest và Gradient Boosting bằng Accuracy, Precision, Recall, F1, ROC-AUC; trực quan hóa confusion matrix, đường ROC, mức độ quan trọng của đặc trưng và decision boundary SVM.",
        "github": "https://github.com/daviddat206-gif/data-portfolio/blob/main/house_price_ml.ipynb", "colab": "", "sample_csv": "",
    },
}

# Phân loại công nghệ cho bộ lọc (phần 3)
LANGUAGES = ["Python", "R", "SQL"]
TOOLS = ["Pandas", "NumPy", "Excel", "Power BI", "Tableau"]
METHODS = ["Data Cleaning", "EDA", "Statistical Analysis", "Machine Learning"]
DATA_TYPES = ["Structured Data", "Text Data", "Time Series", "Image Data"]

# Tên kỹ năng trong CSV -> nhãn dùng trong bộ lọc
SKILL_TO_FILTER = {
    "Python": ("languages", "Python"),
    "SQL Server": ("languages", "SQL"),
    "Pandas": ("tools", "Pandas"),
    "Microsoft Excel": ("tools", "Excel"),
    "Power BI": ("tools", "Power BI"),
    "Tableau": ("tools", "Tableau"),
}

# Công thức điểm thành thạo (0-100): 60% theo thời gian dùng (tối đa 6 tháng) + 40% theo độ phủ dự án
EXP_CAP_MONTHS = 6
W_EXPERIENCE, W_COVERAGE = 0.6, 0.4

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
        "dataset": {"source": TODO, "rows": None, "cols": None,
                    "dtypes": "Số, văn bản, ngày giờ (cập nhật chi tiết)"},
        "preprocessing": [
            "Làm sạch và biến đổi dữ liệu bằng Power Query",
            "Chuẩn hóa kiểu dữ liệu, xử lý giá trị thiếu",
            "Tạo measure DAX cho KPI: lap time, tốc độ, hiệu quả pit stop",
        ],
        "eda": ["Xu hướng hiệu suất theo đội đua và tay đua",
                "Ảnh hưởng của điều kiện thời tiết đến thành tích"],
        "visuals": [],  # ví dụ ["assets/prj001_dashboard.png"]
        "results": "Dashboard Power BI tương tác cho phép khám phá hiệu suất đội đua, tay đua, pit stop và thời tiết.",
        "github": "", "colab": "", "sample_csv": "",
    },
    "PRJ002": {
        "title": "PRJ002 - (cập nhật tên dự án)",
        "methods": ["Data Cleaning", "EDA"],
        "data_type": ["Structured Data"],
        "problem": TODO, "dataset": {"source": TODO, "rows": None, "cols": None, "dtypes": TODO},
        "preprocessing": [TODO], "eda": [TODO], "visuals": [], "results": TODO,
        "github": "", "colab": "", "sample_csv": "",
    },
    "PRJ003": {
        "title": "PRJ003 - (cập nhật tên dự án)",
        "methods": ["EDA"],
        "data_type": ["Structured Data"],
        "problem": TODO, "dataset": {"source": TODO, "rows": None, "cols": None, "dtypes": TODO},
        "preprocessing": [TODO], "eda": [TODO], "visuals": [], "results": TODO,
        "github": "", "colab": "", "sample_csv": "",
    },
    "PRJ004": {
        "title": "PRJ004 - (cập nhật tên dự án)",
        "methods": ["Data Cleaning", "EDA"],
        "data_type": ["Structured Data"],
        "problem": TODO, "dataset": {"source": TODO, "rows": None, "cols": None, "dtypes": TODO},
        "preprocessing": [TODO], "eda": [TODO], "visuals": [], "results": TODO,
        "github": "", "colab": "", "sample_csv": "",
    },
    "PRJ005": {
        "title": "PRJ005 - (cập nhật tên dự án)",
        "methods": ["EDA"],
        "data_type": ["Structured Data"],
        "problem": TODO, "dataset": {"source": TODO, "rows": None, "cols": None, "dtypes": TODO},
        "preprocessing": [TODO], "eda": [TODO], "visuals": [], "results": TODO,
        "github": "", "colab": "", "sample_csv": "",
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

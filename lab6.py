"""Lab 6 - Dashboard học tập cá nhân (Streamlit).

Cấu trúc file (mỗi câu của đề là một TAB riêng):
    Tab 1: KPI tổng quan            Tab 4: Năng lực nổi bật (Bonus)
    Tab 2: Kết quả học tập          Tab 5: Chứng chỉ & Dự án
    Tab 3: Phát triển kỹ năng       Tab 6: Bộ lọc & tương tác (bộ lọc nằm ở thanh bên)
    Tab "Dữ liệu": xem / sửa toàn bộ dữ liệu đầu vào

Chạy:  streamlit run lab6.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Lab 6 - Dashboard học tập cá nhân", page_icon="🎓", layout="wide")

# ============================================================================
# PHẦN A. CẤU HÌNH VÀ DỮ LIỆU MẪU
# ============================================================================
DEFAULT_FILE = Path(__file__).parent / "education_fpt_polytechnic.csv"
STD_COLS = ["Năm học", "Học kỳ", "Môn học", "Tín chỉ", "GPA"]  # GPA: thang 4
DEFAULT_CREDITS = 3  # GIẢ ĐỊNH: file CSV không có tín chỉ

# GIẢ ĐỊNH: file CSV không có học kỳ -> gán tạm. Sửa trong tab "Dữ liệu".
TERM_MAP = {
    "Nhập môn Công nghệ thông tin": ("2024-2025", "HK1"),
    "Kỹ năng học tập": ("2024-2025", "HK1"),
    "Tin học": ("2024-2025", "HK1"),
    "Nhập môn xử lý dữ liệu": ("2024-2025", "HK1"),
    "SQL Cơ bản": ("2024-2025", "HK2"),
    "Phân tích dữ liệu với NumPy": ("2024-2025", "HK2"),
    "Phân tích dữ liệu với Pandas": ("2024-2025", "HK2"),
    "Dự án mẫu (XLDL)": ("2024-2025", "HK2"),
    "Trực quan dữ liệu": ("2025-2026", "HK1"),
    "Câu chuyện dữ liệu": ("2025-2026", "HK1"),
    "Dự án 1 (XLDL)": ("2025-2026", "HK1"),
}

# Khoảng thời gian của từng học kỳ (dùng để gom dữ liệu kỹ năng theo kỳ)
TERM_RANGES = [
    ("HK1 2024-2025", "2024-09-01", "2024-12-31"),
    ("HK2 2024-2025", "2025-01-01", "2025-06-30"),
    ("HK1 2025-2026", "2025-09-01", "2025-12-31"),
]

PROJECT_STATUS = ["Hoàn thành", "Đang thực hiện", "Tạm dừng"]
CERT_STATUS = ["Đã đạt", "Đang theo học"]
STATUS_COLORS = {"Hoàn thành": "#10b981", "Đang thực hiện": "#0ea5e9", "Tạm dừng": "#f59e0b"}

SKILL_COLS = ["Tháng", "Nhóm kỹ năng", "Kỹ năng", "Thành thạo", "Tần suất"]
PROJ_COLS = ["Tên dự án", "Lĩnh vực", "Công nghệ", "Trạng thái", "Bắt đầu", "Kết thúc"]
CERT_COLS = ["Tên chứng chỉ", "Lĩnh vực", "Đơn vị cấp", "Ngày đạt", "Trạng thái"]

# Các tháng có ghi nhận kỹ năng (3 học kỳ, không tính kỳ hè)
MONTHS = pd.to_datetime(
    ["2024-09-01", "2024-10-01", "2024-11-01", "2024-12-01",
     "2025-01-01", "2025-02-01", "2025-03-01", "2025-04-01", "2025-05-01",
     "2025-09-01", "2025-10-01", "2025-11-01", "2025-12-01"]
)

# (Nhóm, Kỹ năng, tháng bắt đầu học [chỉ số 0-12], thành thạo đầu, thành thạo cuối, tần suất đầu, tần suất cuối)
SKILL_SPECS = [
    ("Programming", "Python", 0, 35, 85, 50, 92),
    ("Programming", "R", 6, 5, 30, 5, 20),
    ("Programming", "SQL", 4, 25, 78, 30, 85),
    ("Data Processing", "Pandas", 3, 20, 88, 25, 95),
    ("Data Processing", "NumPy", 3, 18, 75, 20, 70),
    ("Data Processing", "Data Cleaning", 4, 25, 82, 30, 88),
    ("Data Analysis", "EDA", 5, 20, 80, 25, 85),
    ("Data Analysis", "Statistics", 2, 30, 62, 25, 55),
    ("Data Analysis", "Data Mining", 8, 10, 45, 10, 35),
    ("Data Visualization", "Matplotlib", 3, 25, 75, 55, 40),
    ("Data Visualization", "Seaborn", 5, 15, 70, 15, 65),
    ("Data Visualization", "Plotly", 8, 10, 85, 10, 90),
    ("Database", "MySQL", 2, 20, 68, 20, 60),
    ("Database", "PostgreSQL", 9, 5, 40, 5, 30),
    ("Machine Learning", "Regression", 9, 10, 65, 10, 60),
    ("Machine Learning", "Classification", 10, 5, 55, 5, 45),
    ("Machine Learning", "Clustering", 11, 5, 38, 5, 28),
]


def build_skill_history() -> pd.DataFrame:
    """Sinh dữ liệu mẫu: mức thành thạo / tần suất của từng kỹ năng theo tháng."""
    rng = np.random.default_rng(7)
    last = len(MONTHS) - 1
    rows = []
    for group, skill, start, p0, p1, f0, f1 in SKILL_SPECS:
        span = max(last - start, 1)
        for i in range(start, last + 1):
            t = (i - start) / span
            prof = p0 + (p1 - p0) * t + rng.normal(0, 1.5)
            freq = f0 + (f1 - f0) * t + rng.normal(0, 2.5)
            rows.append(
                {
                    "Tháng": MONTHS[i],
                    "Nhóm kỹ năng": group,
                    "Kỹ năng": skill,
                    "Thành thạo": float(np.clip(round(prof), 0, 100)),
                    "Tần suất": float(np.clip(round(freq), 0, 100)),
                }
            )
    return pd.DataFrame(rows, columns=SKILL_COLS)


def sample_projects() -> pd.DataFrame:
    rows = [
        ("Dự án mẫu (XLDL)", "Xử lý dữ liệu", "Python, Pandas", "Hoàn thành", "2025-02-10", "2025-04-20"),
        ("Phân tích điểm thi THPT (EDA)", "Phân tích dữ liệu", "Python, Pandas, Seaborn, Matplotlib", "Hoàn thành", "2025-03-01", "2025-04-15"),
        ("Hệ thống quản lý điểm sinh viên", "Cơ sở dữ liệu", "MySQL, SQL", "Hoàn thành", "2025-01-10", "2025-03-10"),
        ("Thu thập & làm sạch dữ liệu tuyển dụng", "Xử lý dữ liệu", "Python, Pandas, SQL", "Hoàn thành", "2025-05-01", "2025-06-15"),
        ("Dự án 1 (XLDL)", "Phân tích dữ liệu", "Python, Pandas, NumPy, SQL", "Hoàn thành", "2025-09-15", "2025-12-10"),
        ("Dashboard doanh thu cửa hàng", "Trực quan hóa", "Python, Plotly, Streamlit", "Hoàn thành", "2025-10-01", "2025-11-15"),
        ("Dự đoán giá nhà", "Machine Learning", "Python, Pandas, Scikit-learn", "Hoàn thành", "2025-11-01", "2025-12-20"),
        ("Phân cụm khách hàng", "Machine Learning", "Python, Scikit-learn, Plotly", "Đang thực hiện", "2026-01-05", None),
        ("Chatbot hỏi đáp dữ liệu", "Ứng dụng dữ liệu", "Python, Streamlit", "Đang thực hiện", "2026-03-01", None),
        ("Báo cáo Power BI bán lẻ", "Trực quan hóa", "Power BI, SQL", "Tạm dừng", "2026-02-01", None),
    ]
    d = pd.DataFrame(rows, columns=PROJ_COLS)
    d["Bắt đầu"] = pd.to_datetime(d["Bắt đầu"])
    d["Kết thúc"] = pd.to_datetime(d["Kết thúc"])
    return d


def sample_certs() -> pd.DataFrame:
    rows = [
        ("Python for Everybody", "Lập trình", "University of Michigan (Coursera)", "2024-12-15", "Đã đạt"),
        ("Data Visualization (Kaggle Learn)", "Trực quan hóa", "Kaggle", "2025-02-18", "Đã đạt"),
        ("SQL for Data Science", "Cơ sở dữ liệu", "UC Davis (Coursera)", "2025-04-30", "Đã đạt"),
        ("Google Data Analytics", "Phân tích dữ liệu", "Google (Coursera)", "2025-06-20", "Đã đạt"),
        ("TOEIC 600", "Ngoại ngữ", "ETS", "2025-11-10", "Đã đạt"),
        ("Microsoft Power BI Data Analyst (PL-300)", "Trực quan hóa", "Microsoft", "2026-03-18", "Đã đạt"),
        ("Machine Learning Specialization", "Machine Learning", "DeepLearning.AI (Coursera)", None, "Đang theo học"),
        ("IBM Data Science Professional", "Phân tích dữ liệu", "IBM (Coursera)", None, "Đang theo học"),
    ]
    d = pd.DataFrame(rows, columns=CERT_COLS)
    d["Ngày đạt"] = pd.to_datetime(d["Ngày đạt"])
    return d


# ============================================================================
# PHẦN B. HÀM XỬ LÝ DỮ LIỆU (không dùng giao diện)
# ============================================================================
def weighted_gpa(df: pd.DataFrame) -> float:
    """GPA có trọng số theo tín chỉ."""
    if df.empty:
        return 0.0
    total = df["Tín chỉ"].sum()
    if total == 0:
        return 0.0
    return float((df["GPA"] * df["Tín chỉ"]).sum() / total)


def normalize(raw: pd.DataFrame) -> pd.DataFrame:
    """Chuyển file điểm về dạng chuẩn: Năm học, Học kỳ, Môn học, Tín chỉ, GPA."""
    if all(c in raw.columns for c in STD_COLS):
        return raw[STD_COLS].copy()
    if {"subject_name", "gpa"} <= set(raw.columns):
        out = pd.DataFrame(
            {
                "Môn học": raw["subject_name"].astype(str),
                "GPA": pd.to_numeric(raw["gpa"], errors="coerce"),
            }
        )
        unknown = ("Chưa rõ", "Chưa phân kỳ")
        out["Năm học"] = out["Môn học"].map(lambda s: TERM_MAP.get(s, unknown)[0])
        out["Học kỳ"] = out["Môn học"].map(lambda s: TERM_MAP.get(s, unknown)[1])
        out["Tín chỉ"] = DEFAULT_CREDITS
        return out[STD_COLS]
    raise ValueError(
        "Không nhận ra định dạng file. Cần cột `subject_name`, `gpa` hoặc đủ các cột: " + ", ".join(STD_COLS)
    )


def month_to_term(ts) -> str:
    for name, start, end in TERM_RANGES:
        if pd.Timestamp(start) <= ts <= pd.Timestamp(end):
            return name
    return "Ngoài học kỳ"


def clean_grades(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy()
    d["Tín chỉ"] = pd.to_numeric(d["Tín chỉ"], errors="coerce")
    d["GPA"] = pd.to_numeric(d["GPA"], errors="coerce")
    d = d.dropna(subset=["Môn học", "Tín chỉ", "GPA", "Năm học", "Học kỳ"]).reset_index(drop=True)
    d["Năm học"] = d["Năm học"].astype(str)
    d["Học kỳ"] = d["Học kỳ"].astype(str)
    d["Kỳ"] = d["Học kỳ"] + " " + d["Năm học"]
    return d


def clean_skills(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy()
    d["Tháng"] = pd.to_datetime(d["Tháng"], errors="coerce")
    for c in ["Thành thạo", "Tần suất"]:
        d[c] = pd.to_numeric(d[c], errors="coerce").clip(0, 100)
    d = d.dropna(subset=SKILL_COLS).reset_index(drop=True)
    d["Tháng"] = d["Tháng"].dt.to_period("M").dt.to_timestamp()
    d["Kỳ"] = d["Tháng"].apply(month_to_term)
    return d


def clean_projects(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy()
    d["Bắt đầu"] = pd.to_datetime(d["Bắt đầu"], errors="coerce")
    d["Kết thúc"] = pd.to_datetime(d["Kết thúc"], errors="coerce")
    d = d.dropna(subset=["Tên dự án", "Lĩnh vực", "Trạng thái", "Bắt đầu"]).reset_index(drop=True)
    d["Công nghệ"] = d["Công nghệ"].fillna("").astype(str)
    d["Danh sách công nghệ"] = d["Công nghệ"].apply(lambda s: [t.strip() for t in s.split(",") if t.strip()])
    d["Số dự án"] = 1
    return d


def clean_certs(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy()
    d["Ngày đạt"] = pd.to_datetime(d["Ngày đạt"], errors="coerce")
    d = d.dropna(subset=["Tên chứng chỉ", "Lĩnh vực", "Đơn vị cấp", "Trạng thái"]).reset_index(drop=True)
    return d


def latest_skills(sdf: pd.DataFrame) -> pd.DataFrame:
    """Dòng mới nhất của mỗi kỹ năng."""
    return sdf.sort_values("Tháng").groupby("Kỹ năng", as_index=False).tail(1)


def skill_progress(sdf: pd.DataFrame) -> pd.DataFrame:
    """Mỗi kỹ năng: mức đầu kỳ, mức hiện tại, tần suất hiện tại và mức tiến bộ."""
    ordered = sdf.sort_values("Tháng")
    first = ordered.groupby("Kỹ năng").head(1).set_index("Kỹ năng")
    last = ordered.groupby("Kỹ năng").tail(1).set_index("Kỹ năng")
    out = pd.DataFrame(
        {
            "Nhóm kỹ năng": last["Nhóm kỹ năng"],
            "Đầu kỳ": first["Thành thạo"],
            "Thành thạo": last["Thành thạo"],
            "Tần suất": last["Tần suất"],
        }
    )
    out["Tiến bộ"] = out["Thành thạo"] - out["Đầu kỳ"]
    return out.reset_index()


def skill_timeseries(sdf: pd.DataFrame, metric: str, by_term: bool, by_skill: bool):
    """Trung bình chỉ số theo mốc thời gian (tháng hoặc học kỳ)."""
    d = sdf.copy()
    if by_term:
        d["Mốc"] = d["Kỳ"]
        order = d.groupby("Kỳ")["Tháng"].min().sort_values().index.tolist()
    else:
        d["Mốc"] = d["Tháng"].dt.strftime("%Y-%m")
        order = sorted(d["Mốc"].unique().tolist())
    key = "Kỹ năng" if by_skill else "Nhóm kỹ năng"
    g = d.groupby(["Mốc", key], as_index=False)[metric].mean()
    return g, order, key


# ---- Tiêu chí đánh giá năng lực (câu 4) ------------------------------------
def _mean_or_none(values):
    s = pd.Series(values, dtype="float64").dropna()
    return float(s.mean()) if len(s) else None


def crit_skill(sdf, groups, col):
    sub = sdf[sdf["Nhóm kỹ năng"].isin(groups)]
    if sub.empty:
        return None
    return _mean_or_none(latest_skills(sub)[col])


def crit_grade(gdf, keywords):
    """Điểm trung bình (quy về 0-100) của các môn có tên chứa từ khóa."""
    if gdf.empty:
        return None
    mask = gdf["Môn học"].apply(lambda s: any(k.lower() in s.lower() for k in keywords))
    if not mask.any():
        return None
    return float(gdf.loc[mask, "GPA"].mean()) / 4 * 100


def crit_proj_done(pdf, fields, per=3):
    """Số dự án hoàn thành trong các lĩnh vực (đạt `per` dự án = 100 điểm)."""
    if pdf.empty:
        return None
    n = int((pdf["Lĩnh vực"].isin(fields) & (pdf["Trạng thái"] == "Hoàn thành")).sum())
    return min(100.0, n / per * 100)


def crit_cert(cdf, fields, per=2):
    """Số chứng chỉ đã đạt trong các lĩnh vực (đạt `per` chứng chỉ = 100 điểm)."""
    if cdf.empty:
        return None
    n = int((cdf["Lĩnh vực"].isin(fields) & (cdf["Trạng thái"] == "Đã đạt")).sum())
    return min(100.0, n / per * 100)


def crit_completion(pdf):
    if pdf.empty:
        return None
    return float((pdf["Trạng thái"] == "Hoàn thành").mean() * 100)


def crit_volume(pdf, per=5):
    if pdf.empty:
        return None
    return min(100.0, len(pdf) / per * 100)


# Mỗi năng lực = danh sách tiêu chí (tên, hàm tính điểm 0-100, trọng số). Tổng trọng số mỗi nhóm = 1.
COMPETENCIES = {
    "Lập trình & xử lý dữ liệu": [
        ("Mức thành thạo kỹ năng Programming + Data Processing",
         lambda g, s, p, c: crit_skill(s, ["Programming", "Data Processing"], "Thành thạo"), 0.35),
        ("Tần suất sử dụng kỹ năng Programming + Data Processing",
         lambda g, s, p, c: crit_skill(s, ["Programming", "Data Processing"], "Tần suất"), 0.15),
        ("Điểm học phần Pandas / NumPy / SQL / Tin học / Nhập môn XLDL",
         lambda g, s, p, c: crit_grade(g, ["pandas", "numpy", "sql", "tin học", "xử lý dữ liệu"]), 0.25),
        ("Dự án Xử lý dữ liệu / CSDL hoàn thành (3 dự án = 100 điểm)",
         lambda g, s, p, c: crit_proj_done(p, ["Xử lý dữ liệu", "Cơ sở dữ liệu"]), 0.25),
    ],
    "Phân tích & khai phá dữ liệu": [
        ("Mức thành thạo nhóm Data Analysis",
         lambda g, s, p, c: crit_skill(s, ["Data Analysis"], "Thành thạo"), 0.35),
        ("Tần suất sử dụng nhóm Data Analysis",
         lambda g, s, p, c: crit_skill(s, ["Data Analysis"], "Tần suất"), 0.15),
        ("Điểm học phần Phân tích dữ liệu / Câu chuyện dữ liệu",
         lambda g, s, p, c: crit_grade(g, ["phân tích dữ liệu", "câu chuyện dữ liệu"]), 0.25),
        ("Dự án Phân tích dữ liệu hoàn thành (3 dự án = 100 điểm)",
         lambda g, s, p, c: crit_proj_done(p, ["Phân tích dữ liệu"]), 0.15),
        ("Chứng chỉ Phân tích dữ liệu (2 chứng chỉ = 100 điểm)",
         lambda g, s, p, c: crit_cert(c, ["Phân tích dữ liệu"]), 0.10),
    ],
    "Trực quan hóa dữ liệu": [
        ("Mức thành thạo nhóm Data Visualization",
         lambda g, s, p, c: crit_skill(s, ["Data Visualization"], "Thành thạo"), 0.35),
        ("Tần suất sử dụng nhóm Data Visualization",
         lambda g, s, p, c: crit_skill(s, ["Data Visualization"], "Tần suất"), 0.15),
        ("Điểm học phần Trực quan dữ liệu / Câu chuyện dữ liệu",
         lambda g, s, p, c: crit_grade(g, ["trực quan", "câu chuyện dữ liệu"]), 0.20),
        ("Dự án Trực quan hóa hoàn thành (3 dự án = 100 điểm)",
         lambda g, s, p, c: crit_proj_done(p, ["Trực quan hóa"]), 0.20),
        ("Chứng chỉ Trực quan hóa (2 chứng chỉ = 100 điểm)",
         lambda g, s, p, c: crit_cert(c, ["Trực quan hóa"]), 0.10),
    ],
    "Xây dựng mô hình Machine Learning": [
        ("Mức thành thạo nhóm Machine Learning",
         lambda g, s, p, c: crit_skill(s, ["Machine Learning"], "Thành thạo"), 0.40),
        ("Tần suất sử dụng nhóm Machine Learning",
         lambda g, s, p, c: crit_skill(s, ["Machine Learning"], "Tần suất"), 0.20),
        ("Dự án Machine Learning hoàn thành (3 dự án = 100 điểm)",
         lambda g, s, p, c: crit_proj_done(p, ["Machine Learning"]), 0.25),
        ("Chứng chỉ Machine Learning (2 chứng chỉ = 100 điểm)",
         lambda g, s, p, c: crit_cert(c, ["Machine Learning"]), 0.15),
    ],
    "Nghiên cứu & giải quyết vấn đề": [
        ("Mức thành thạo nhóm Data Analysis + Machine Learning",
         lambda g, s, p, c: crit_skill(s, ["Data Analysis", "Machine Learning"], "Thành thạo"), 0.30),
        ("Điểm học phần Kỹ năng học tập / Câu chuyện dữ liệu",
         lambda g, s, p, c: crit_grade(g, ["kỹ năng học tập", "câu chuyện dữ liệu"]), 0.20),
        ("Dự án Phân tích / Machine Learning hoàn thành (3 dự án = 100 điểm)",
         lambda g, s, p, c: crit_proj_done(p, ["Phân tích dữ liệu", "Machine Learning"]), 0.30),
        ("Chứng chỉ Phân tích / Machine Learning (2 chứng chỉ = 100 điểm)",
         lambda g, s, p, c: crit_cert(c, ["Phân tích dữ liệu", "Machine Learning"]), 0.20),
    ],
    "Làm việc nhóm & quản lý dự án": [
        ("Điểm học phần Dự án (XLDL)",
         lambda g, s, p, c: crit_grade(g, ["dự án"]), 0.30),
        ("Tỷ lệ dự án đã hoàn thành",
         lambda g, s, p, c: crit_completion(p), 0.30),
        ("Số dự án tham gia (5 dự án = 100 điểm)",
         lambda g, s, p, c: crit_volume(p), 0.25),
        ("Điểm học phần Kỹ năng học tập",
         lambda g, s, p, c: crit_grade(g, ["kỹ năng học tập"]), 0.15),
    ],
}


def score_competency(criteria, g, s, p, c):
    """Trả về (điểm tổng hợp 0-100, bảng chi tiết từng tiêu chí).

    Tiêu chí thiếu dữ liệu sẽ bị bỏ qua và trọng số của các tiêu chí còn lại được chia lại.
    """
    rows = [{"Tiêu chí": name, "Trọng số": w, "Điểm (0-100)": fn(g, s, p, c)} for name, fn, w in criteria]
    table = pd.DataFrame(rows)
    table["Điểm (0-100)"] = pd.to_numeric(table["Điểm (0-100)"], errors="coerce")
    ok = table["Điểm (0-100)"].notna()
    if not ok.any():
        return None, table
    total = float((table.loc[ok, "Điểm (0-100)"] * table.loc[ok, "Trọng số"]).sum() / table.loc[ok, "Trọng số"].sum())
    return total, table


# ============================================================================
# PHẦN C. HÀM VẼ / GIAO DIỆN DÙNG CHUNG
# ============================================================================
def show(fig, key: str):
    st.plotly_chart(fig, key=key)


def card(icon: str, name: str, value: str, desc: str, color: str) -> str:
    return f"""
    <div style="border-top:5px solid {color};border-radius:10px;padding:14px 16px;
                background:rgba(128,128,128,0.08);height:100%;">
      <div style="font-size:26px;">{icon}</div>
      <div style="font-size:13px;opacity:.75;margin-top:2px;">{name}</div>
      <div style="font-size:30px;font-weight:700;color:{color};line-height:1.2;">{value}</div>
      <div style="font-size:12px;opacity:.65;margin-top:4px;">{desc}</div>
    </div>"""


def radar(categories, series: dict, key: str, title: str):
    cats = list(categories)
    fig = go.Figure()
    for name, vals in series.items():
        vals = list(vals)
        fig.add_trace(
            go.Scatterpolar(
                r=vals + [vals[0]],
                theta=cats + [cats[0]],
                fill="toself",
                name=name,
                hovertemplate="%{theta}<br>" + name + ": %{r:.0f}<extra></extra>",
            )
        )
    fig.update_layout(title=title, polar=dict(radialaxis=dict(visible=True, range=[0, 100])))
    show(fig, key)


def describe_selection(selected, options) -> str:
    if not selected:
        return "(chưa chọn)"
    if len(selected) == len(options):
        return "Tất cả"
    return ", ".join(str(x) for x in selected)


# ============================================================================
# PHẦN D. NẠP DỮ LIỆU
# ============================================================================
st.sidebar.header("📥 Dữ liệu điểm")
uploaded = st.sidebar.file_uploader("Tải file điểm khác (CSV / Excel)", type=["csv", "xlsx", "xls"])

try:
    if uploaded is not None:
        raw = pd.read_excel(uploaded) if uploaded.name.lower().endswith((".xlsx", ".xls")) else pd.read_csv(uploaded)
        source_key = uploaded.name
    elif DEFAULT_FILE.exists():
        raw = pd.read_csv(DEFAULT_FILE)
        source_key = DEFAULT_FILE.name
    else:
        st.info("Chưa có dữ liệu. Hãy đặt file `education_fpt_polytechnic.csv` cùng thư mục hoặc tải lên ở thanh bên.")
        st.stop()
    grades_base = normalize(raw)
except Exception as exc:  # noqa: BLE001
    st.sidebar.error(f"Lỗi đọc dữ liệu: {exc}")
    st.stop()
st.sidebar.caption(f"Đang dùng: **{source_key}**")

st.title("🎓 Lab 6 - Dashboard học tập cá nhân")
if {"school", "major", "degree"} <= set(raw.columns) and len(raw):
    r0 = raw.iloc[0]
    st.caption(f"{r0['school']} · Ngành {r0['major']} · {r0['degree']} · {r0.get('start_date', '')} → {r0.get('end_date', '')}")

tab1, tab2, tab3, tab4, tab5, tab6, tab_data = st.tabs(
    [
        "1️⃣ KPI tổng quan",
        "2️⃣ Kết quả học tập",
        "3️⃣ Phát triển kỹ năng",
        "4️⃣ Năng lực nổi bật (Bonus)",
        "5️⃣ Chứng chỉ & Dự án",
        "6️⃣ Bộ lọc & tương tác",
        "📂 Dữ liệu",
    ]
)

# ----------------------------------------------------------------------------
# TAB DỮ LIỆU: xem và sửa toàn bộ dữ liệu đầu vào (KPI, biểu đồ tự cập nhật)
# ----------------------------------------------------------------------------
with tab_data:
    st.subheader("Dữ liệu đầu vào")
    st.info(
        "Chỉ **bảng điểm** lấy từ file CSV của bạn. Dữ liệu **kỹ năng, dự án, chứng chỉ** là **dữ liệu mẫu** do mình tạo "
        "(file CSV không có). Bạn có thể sửa trực tiếp trong các bảng dưới đây, mọi KPI và biểu đồ sẽ tự cập nhật."
    )

    st.markdown("#### 1. Bảng điểm")
    st.caption("File gốc không có học kỳ và tín chỉ nên được gán tạm (3 tín chỉ/môn). Hãy sửa lại cho đúng.")
    edited_grades = st.data_editor(grades_base, num_rows="dynamic", key=f"ed_grades_{source_key}")

    st.markdown("#### 2. Kỹ năng theo tháng (mẫu)")
    st.caption("Thành thạo và Tần suất sử dụng: thang 0–100.")
    edited_skills = st.data_editor(
        build_skill_history(),
        num_rows="dynamic",
        key="ed_skills",
        column_config={
            "Tháng": st.column_config.DateColumn("Tháng", format="YYYY-MM"),
            "Thành thạo": st.column_config.NumberColumn("Thành thạo", min_value=0, max_value=100, step=1),
            "Tần suất": st.column_config.NumberColumn("Tần suất", min_value=0, max_value=100, step=1),
        },
    )

    st.markdown("#### 3. Dự án cá nhân (mẫu)")
    st.caption("Cột Công nghệ: nhiều công nghệ cách nhau bằng dấu phẩy. Dự án chưa kết thúc để trống cột Kết thúc.")
    edited_projects = st.data_editor(
        sample_projects(),
        num_rows="dynamic",
        key="ed_projects",
        column_config={
            "Trạng thái": st.column_config.SelectboxColumn("Trạng thái", options=PROJECT_STATUS),
            "Bắt đầu": st.column_config.DateColumn("Bắt đầu", format="YYYY-MM-DD"),
            "Kết thúc": st.column_config.DateColumn("Kết thúc", format="YYYY-MM-DD"),
        },
    )

    st.markdown("#### 4. Chứng chỉ (mẫu)")
    st.caption("Chứng chỉ đang theo học để trống cột Ngày đạt.")
    edited_certs = st.data_editor(
        sample_certs(),
        num_rows="dynamic",
        key="ed_certs",
        column_config={
            "Trạng thái": st.column_config.SelectboxColumn("Trạng thái", options=CERT_STATUS),
            "Ngày đạt": st.column_config.DateColumn("Ngày đạt", format="YYYY-MM-DD"),
        },
    )

grades = clean_grades(edited_grades)
skills = clean_skills(edited_skills)
projects = clean_projects(edited_projects)
certs = clean_certs(edited_certs)

# ============================================================================
# PHẦN E. BỘ LỌC (CÂU 6) - đặt ở thanh bên, áp dụng cho toàn bộ dashboard
# ============================================================================
st.sidebar.markdown("---")
st.sidebar.header("🎛️ 6. Bộ lọc & tương tác")

# --- Lọc điểm học tập theo năm học / học kỳ
st.sidebar.markdown("**🎓 Điểm học tập**")
ordered_terms = (
    grades[["Năm học", "Học kỳ", "Kỳ"]].drop_duplicates().sort_values(["Năm học", "Học kỳ"])["Kỳ"].tolist()
)
all_years = sorted(grades["Năm học"].unique().tolist())
sel_years = st.sidebar.multiselect("Năm học", all_years, default=all_years)
term_options = [t for t in ordered_terms if t.split(" ", 1)[1] in sel_years]
sel_terms = st.sidebar.multiselect("Học kỳ", term_options, default=term_options)

# --- Lọc kỹ năng theo nhóm chuyên môn
st.sidebar.markdown("**🧠 Kỹ năng**")
all_groups = sorted(skills["Nhóm kỹ năng"].unique().tolist())
sel_groups = st.sidebar.multiselect("Nhóm kỹ năng", all_groups, default=all_groups)

# --- Lọc dự án theo lĩnh vực / công nghệ
st.sidebar.markdown("**📁 Dự án**")
all_fields = sorted(projects["Lĩnh vực"].unique().tolist())
sel_fields = st.sidebar.multiselect("Lĩnh vực dự án", all_fields, default=all_fields)
all_techs = sorted({t for lst in projects["Danh sách công nghệ"] for t in lst})
sel_techs = st.sidebar.multiselect("Công nghệ sử dụng", all_techs, default=all_techs)

# --- Khoảng thời gian theo dõi
st.sidebar.markdown("**📅 Khoảng thời gian theo dõi**")
candidates = []
for frame, col in [(skills, "Tháng"), (projects, "Bắt đầu"), (projects, "Kết thúc"), (certs, "Ngày đạt")]:
    if len(frame):
        candidates += frame[col].dropna().tolist()
if candidates:
    min_d, max_d = min(candidates).date(), max(candidates).date()
else:
    min_d = max_d = pd.Timestamp.today().date()
date_range = st.sidebar.date_input("Từ ngày – đến ngày", value=(min_d, max_d), min_value=min_d, max_value=max_d)
if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    d0, d1 = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
else:
    d0, d1 = pd.Timestamp(min_d), pd.Timestamp(max_d)
    st.sidebar.caption("Hãy chọn đủ ngày bắt đầu và ngày kết thúc.")

# --- Quy ước và mục tiêu
st.sidebar.markdown("---")
st.sidebar.header("📏 Quy ước & mục tiêu")
pass_gpa = st.sidebar.number_input("GPA tối thiểu để ĐẠT môn (thang 4)", 0.0, 4.0, 1.0, 0.25)
good_gpa = st.sidebar.number_input("GPA từ mức này là môn TỐT (thang 4)", 0.0, 4.0, 3.0, 0.25)
goal_gpa = st.sidebar.number_input("Mục tiêu GPA tích lũy ≥", 0.0, 4.0, 3.0, 0.1)
goal_good_rate = st.sidebar.number_input("Mục tiêu tỷ lệ môn tốt ≥ (%)", 0, 100, 70, 5)
goal_projects = st.sidebar.number_input("Mục tiêu số dự án ≥", 0, 50, 5, 1)
goal_certs = st.sidebar.number_input("Mục tiêu số chứng chỉ ≥", 0, 50, 5, 1)

# --- Áp dụng bộ lọc
grades["Đạt"] = grades["GPA"] >= pass_gpa
gdf = grades[grades["Kỳ"].isin(sel_terms)].copy()

month_start = d0.to_period("M").to_timestamp()
sdf = skills[skills["Nhóm kỹ năng"].isin(sel_groups) & (skills["Tháng"] >= month_start) & (skills["Tháng"] <= d1)].copy()

pdf = projects[projects["Lĩnh vực"].isin(sel_fields)].copy()
if len(sel_techs) < len(all_techs):
    pdf = pdf[pdf["Danh sách công nghệ"].apply(lambda lst: any(t in sel_techs for t in lst))]
pdf = pdf[(pdf["Bắt đầu"] <= d1) & (pdf["Kết thúc"].isna() | (pdf["Kết thúc"] >= d0))].copy()

cdf = certs[certs["Ngày đạt"].isna() | ((certs["Ngày đạt"] >= d0) & (certs["Ngày đạt"] <= d1))].copy()

# ============================================================================
# TAB 1 - KPI TỔNG QUAN (câu 1)
# ============================================================================
n_skills = int(sdf["Kỹ năng"].nunique()) if len(sdf) else 0
n_projects = len(pdf)
n_certs = int((cdf["Trạng thái"] == "Đã đạt").sum())
gpa_all = weighted_gpa(gdf)
credits_done = int(gdf.loc[gdf["Đạt"], "Tín chỉ"].sum()) if len(gdf) else 0
good_rate_all = float((gdf["GPA"] >= good_gpa).mean() * 100) if len(gdf) else 0.0
all_pass = bool(gdf["Đạt"].all()) if len(gdf) else False
n_pass_all = int(gdf["Đạt"].sum()) if len(gdf) else 0

goals = [
    (f"GPA tích lũy ≥ {goal_gpa:g}", gpa_all >= goal_gpa, f"hiện tại {gpa_all:.2f}"),
    ("Đạt tất cả các môn", all_pass, f"{n_pass_all}/{len(gdf)} môn đạt"),
    (f"Tỷ lệ môn tốt ≥ {goal_good_rate}%", good_rate_all >= goal_good_rate, f"hiện tại {good_rate_all:.0f}%"),
    (f"Số dự án ≥ {goal_projects}", n_projects >= goal_projects, f"hiện tại {n_projects}"),
    (f"Số chứng chỉ đạt ≥ {goal_certs}", n_certs >= goal_certs, f"hiện tại {n_certs}"),
]
goal_done = sum(1 for g in goals if g[1])
goal_rate = goal_done / len(goals) * 100

with tab1:
    st.subheader("1. Tổng quan KPI cá nhân")
    st.caption("Các KPI tính theo bộ lọc đang chọn ở thanh bên.")
    kpis = [
        ("🧠", "Tổng số kỹ năng", str(n_skills), "Kỹ năng đã học và tích lũy", "#6366f1"),
        ("📁", "Tổng số dự án", str(n_projects), "Dự án đã tham gia / hoàn thành", "#0ea5e9"),
        ("🏅", "Tổng số chứng chỉ", str(n_certs), "Chứng chỉ đã đạt được", "#f59e0b"),
        ("🎓", "GPA tích lũy", f"{gpa_all:.2f}", "Trung bình có trọng số (thang 4)", "#10b981"),
        ("📚", "Số tín chỉ", str(credits_done), "Tín chỉ đã hoàn thành (môn đạt)", "#ec4899"),
        ("🎯", "Hoàn thành mục tiêu", f"{goal_rate:.0f}%", f"{goal_done}/{len(goals)} mục tiêu đã đạt", "#ef4444"),
    ]
    for col, k in zip(st.columns(6), kpis):
        col.markdown(card(*k), unsafe_allow_html=True)

    with st.expander("Chi tiết các mục tiêu"):
        for name, ok, note in goals:
            st.write(f"{'✅' if ok else '❌'} {name} — {note}")
        st.caption("Mục tiêu đặt ở thanh bên (mục *Quy ước & mục tiêu*).")

# ============================================================================
# TAB 2 - KẾT QUẢ HỌC TẬP (câu 2)
# ============================================================================
with tab2:
    st.subheader("2. Thống kê và đánh giá kết quả học tập")
    if gdf.empty:
        st.info("Không có dữ liệu điểm cho bộ lọc năm học / học kỳ đang chọn.")
    else:
        terms_in_view = [t for t in ordered_terms if t in sel_terms]
        term_rows = {}
        for term, g in gdf.groupby("Kỳ"):
            term_rows[term] = {
                "GPA": weighted_gpa(g),
                "Số môn": len(g),
                "Tín chỉ hoàn thành": g.loc[g["Đạt"], "Tín chỉ"].sum(),
                "Môn đạt": int(g["Đạt"].sum()),
                "Môn chưa đạt": int((~g["Đạt"]).sum()),
            }
        by_term = pd.DataFrame.from_dict(term_rows, orient="index").reindex(terms_in_view)

        n_pass = int(gdf["Đạt"].sum())
        n_fail = int((~gdf["Đạt"]).sum())
        n_good = int((gdf["GPA"] >= good_gpa).sum())

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("GPA (vùng đang chọn)", f"{weighted_gpa(gdf):.2f}")
        m2.metric("Tín chỉ hoàn thành", int(gdf.loc[gdf["Đạt"], "Tín chỉ"].sum()))
        m3.metric("Môn đạt / chưa đạt", f"{n_pass} / {n_fail}")
        m4.metric(f"Tỷ lệ môn tốt (GPA ≥ {good_gpa:g})", f"{n_good / len(gdf) * 100:.0f}%")

        c1, c2 = st.columns(2)
        fig = go.Figure(
            go.Bar(
                x=by_term.index, y=by_term["GPA"], marker_color="#6366f1",
                text=by_term["GPA"].round(2), textposition="outside",
                hovertemplate="<b>%{x}</b><br>GPA: %{y:.2f}<extra></extra>",
            )
        )
        fig.update_layout(title="So sánh GPA giữa các học kỳ", yaxis=dict(range=[0, 4.3], title="GPA (thang 4)"))
        with c1:
            show(fig, "t2_bar_gpa")

        fig = go.Figure(
            go.Scatter(
                x=by_term.index, y=by_term["GPA"], mode="lines+markers",
                line=dict(color="#10b981", width=3), marker=dict(size=9),
                hovertemplate="<b>%{x}</b><br>GPA: %{y:.2f}<extra></extra>",
            )
        )
        fig.update_layout(title="Xu hướng GPA theo thời gian", yaxis=dict(range=[0, 4.3], title="GPA (thang 4)"))
        with c2:
            show(fig, "t2_line_gpa")

        c3, c4 = st.columns(2)
        fig = go.Figure(
            go.Pie(
                labels=["Đạt", "Chưa đạt"], values=[n_pass, n_fail], hole=0.55,
                marker=dict(colors=["#10b981", "#ef4444"]),
                hovertemplate="%{label}: %{value} môn (%{percent})<extra></extra>",
            )
        )
        fig.update_layout(title="Tỷ lệ môn đạt và chưa đạt")
        with c3:
            show(fig, "t2_donut")

        by_course = gdf.groupby("Môn học")["GPA"].mean().sort_values()
        fig = go.Figure(
            go.Bar(
                x=by_course.values, y=by_course.index, orientation="h", marker_color="#0ea5e9",
                hovertemplate="<b>%{y}</b><br>GPA: %{x:.2f}<extra></extra>",
            )
        )
        fig.update_layout(
            title="Điểm trung bình từng môn học",
            xaxis=dict(range=[0, 4], title="GPA (thang 4)"),
            height=max(350, 30 * len(by_course) + 120),
        )
        with c4:
            show(fig, "t2_bar_course")

        pivot = gdf.pivot_table(index="Môn học", columns="Kỳ", values="GPA", aggfunc="mean").reindex(columns=terms_in_view)
        fig = go.Figure(
            go.Heatmap(
                z=pivot.values, x=pivot.columns, y=pivot.index, colorscale="RdYlGn", zmin=0, zmax=4,
                hoverongaps=False, texttemplate="%{z:.2f}",
                hovertemplate="Học kỳ: %{x}<br>Môn học: %{y}<br>GPA: %{z:.2f}<extra></extra>",
                colorbar=dict(title="GPA"),
            )
        )
        fig.update_layout(title="Heatmap điểm số theo môn học và học kỳ", height=max(350, 32 * len(pivot) + 120))
        show(fig, "t2_heatmap")

        with st.expander("Xem bảng thống kê theo học kỳ"):
            st.dataframe(by_term.round(2))

        st.markdown("#### So sánh kết quả giữa hai kỳ học")
        if len(ordered_terms) < 2:
            st.info("Cần ít nhất 2 học kỳ để so sánh.")
        else:
            s1, s2 = st.columns(2)
            term_a = s1.selectbox("Kỳ A", ordered_terms, index=0)
            term_b = s2.selectbox("Kỳ B", ordered_terms, index=len(ordered_terms) - 1)
            da, db = grades[grades["Kỳ"] == term_a], grades[grades["Kỳ"] == term_b]

            def stats(d: pd.DataFrame) -> dict:
                return {
                    "GPA": weighted_gpa(d),
                    "Số môn": float(len(d)),
                    "Tín chỉ đạt": float(d.loc[d["Đạt"], "Tín chỉ"].sum()),
                    "Môn đạt": float(d["Đạt"].sum()),
                }

            sa, sb = stats(da), stats(db)
            for col, key in zip(st.columns(4), sa):
                col.metric(f"{key}: {term_a} → {term_b}", f"{sb[key]:.2f}", f"{sb[key] - sa[key]:+.2f}")

            both = (
                pd.concat([da.assign(Nhóm=term_a), db.assign(Nhóm=term_b)])
                .groupby(["Môn học", "Nhóm"], as_index=False)["GPA"].mean()
            )
            if both.empty:
                st.info("Hai kỳ đã chọn chưa có môn nào.")
            else:
                fig = px.bar(both, x="Môn học", y="GPA", color="Nhóm", barmode="group", title="GPA từng môn của hai kỳ")
                fig.update_traces(hovertemplate="Học kỳ: %{fullData.name}<br>Môn: %{x}<br>GPA: %{y:.2f}<extra></extra>")
                fig.update_layout(yaxis=dict(range=[0, 4]))
                show(fig, "t2_compare")

# ============================================================================
# TAB 3 - PHÁT TRIỂN KỸ NĂNG (câu 3)
# ============================================================================
with tab3:
    st.subheader("3. Phân tích mức độ phát triển kỹ năng")
    st.caption("Dữ liệu kỹ năng là dữ liệu mẫu (sửa ở tab Dữ liệu). Thang điểm 0–100. Lọc theo nhóm kỹ năng và khoảng thời gian ở thanh bên.")
    if sdf.empty:
        st.info("Không có dữ liệu kỹ năng cho bộ lọc đang chọn.")
    else:
        prog = skill_progress(sdf)

        # ---- 3.1 Số lượng kỹ năng theo nhóm
        st.markdown("#### 3.1 Số lượng kỹ năng theo từng nhóm")
        cnt = prog.groupby("Nhóm kỹ năng")["Kỹ năng"].nunique()
        cnt_df = pd.DataFrame({"Nhóm kỹ năng": cnt.index, "Số kỹ năng": cnt.values})
        a, b = st.columns([1, 1])
        fig = px.bar(cnt_df, x="Nhóm kỹ năng", y="Số kỹ năng", color="Nhóm kỹ năng", text="Số kỹ năng")
        fig.update_layout(showlegend=False, title="Số kỹ năng mỗi nhóm")
        with a:
            show(fig, "t3_count")
        with b:
            lst = prog.groupby("Nhóm kỹ năng")["Kỹ năng"].apply(lambda s: ", ".join(sorted(s)))
            st.dataframe(pd.DataFrame({"Nhóm kỹ năng": lst.index, "Các kỹ năng": lst.values}))

        # ---- 3.2 Mức độ thường xuyên sử dụng từng kỹ năng
        st.markdown("#### 3.2 Mức độ thường xuyên sử dụng của từng kỹ năng (0–100)")
        fig = px.bar(
            prog.sort_values("Tần suất"), x="Tần suất", y="Kỹ năng", color="Nhóm kỹ năng", orientation="h",
            range_x=[0, 100], hover_data={"Thành thạo": True, "Tần suất": True, "Nhóm kỹ năng": True},
            title="Tần suất sử dụng từng kỹ năng (mốc gần nhất)",
        )
        fig.update_layout(height=max(380, 28 * len(prog) + 120))
        show(fig, "t3_bar_freq")

        # ---- 3.3 Radar theo nhóm
        st.markdown("#### 3.3 So sánh giữa các nhóm kỹ năng (Radar)")
        grp = prog.groupby("Nhóm kỹ năng")[["Tần suất", "Thành thạo"]].mean()
        if len(grp) >= 3:
            radar(grp.index, {"Tần suất sử dụng": grp["Tần suất"], "Mức thành thạo": grp["Thành thạo"]},
                  "t3_radar", "Tần suất sử dụng và mức thành thạo theo nhóm")
        else:
            st.info("Chọn ít nhất 3 nhóm kỹ năng để hiển thị radar chart.")

        # ---- 3.4 Sự thay đổi theo thời gian
        st.markdown("#### 3.4 Sự thay đổi theo thời gian")
        o1, o2, o3 = st.columns(3)
        metric = o1.selectbox("Chỉ số", ["Thành thạo", "Tần suất"], key="t3_metric")
        unit = o2.radio("Theo", ["Tháng", "Học kỳ"], horizontal=True, key="t3_unit")
        level = o3.radio("Hiển thị", ["Theo nhóm", "Theo từng kỹ năng"], horizontal=True, key="t3_level")
        ts, order, key_col = skill_timeseries(sdf, metric, unit == "Học kỳ", level == "Theo từng kỹ năng")
        fig = px.line(ts, x="Mốc", y=metric, color=key_col, markers=True, category_orders={"Mốc": order},
                      title=f"{metric} theo {unit.lower()}")
        fig.update_layout(yaxis=dict(range=[0, 100], title=f"{metric} (0–100)"), xaxis_title=unit)
        show(fig, "t3_line")

        # ---- 3.5 So sánh phát triển giữa các nhóm
        st.markdown("#### 3.5 So sánh mức độ phát triển giữa các nhóm kỹ năng")
        gp = prog.groupby("Nhóm kỹ năng")[["Đầu kỳ", "Thành thạo", "Tiến bộ"]].mean().reset_index()
        gp = gp.rename(columns={"Thành thạo": "Hiện tại"})
        long = gp.melt(id_vars="Nhóm kỹ năng", value_vars=["Đầu kỳ", "Hiện tại"], var_name="Mốc", value_name="Thành thạo TB")
        fig = px.bar(long, x="Nhóm kỹ năng", y="Thành thạo TB", color="Mốc", barmode="group",
                     title="Mức thành thạo trung bình: đầu kỳ so với hiện tại")
        fig.update_layout(yaxis=dict(range=[0, 100]))
        show(fig, "t3_group_compare")
        best_grp = gp.sort_values("Tiến bộ", ascending=False).iloc[0]
        st.write(f"➡️ Nhóm phát triển nhanh nhất: **{best_grp['Nhóm kỹ năng']}** (+{best_grp['Tiến bộ']:.0f} điểm).")
        st.dataframe(gp.round(1))

        # ---- 3.6 Tiến bộ nhiều nhất / cần cải thiện
        st.markdown("#### 3.6 Kỹ năng tiến bộ nhiều nhất và kỹ năng cần cải thiện")
        top = prog.sort_values("Tiến bộ", ascending=False).iloc[0]
        need = prog.sort_values(["Thành thạo", "Tiến bộ"]).head(3)
        k1, k2 = st.columns(2)
        k1.metric("🚀 Tiến bộ nhiều nhất", top["Kỹ năng"], f"{top['Tiến bộ']:+.0f} điểm ({top['Đầu kỳ']:.0f} → {top['Thành thạo']:.0f})")
        k2.metric("⚠️ Cần cải thiện nhất", need.iloc[0]["Kỹ năng"], f"thành thạo chỉ {need.iloc[0]['Thành thạo']:.0f}/100", delta_color="off")
        st.markdown("**Top 3 kỹ năng cần cải thiện** (mức thành thạo thấp nhất):")
        st.dataframe(need[["Kỹ năng", "Nhóm kỹ năng", "Thành thạo", "Tần suất", "Tiến bộ"]].reset_index(drop=True))
        st.caption("Tiến bộ = mức thành thạo mốc gần nhất − mức thành thạo mốc đầu tiên của kỹ năng đó trong khoảng thời gian đang chọn.")

# ============================================================================
# TAB 4 - NĂNG LỰC NỔI BẬT (câu 4 - Bonus)
# ============================================================================
with tab4:
    st.subheader("4. Thống kê và phân tích các nhóm năng lực nổi bật (Bonus)")
    st.caption(
        "Mỗi nhóm năng lực được chấm 0–100 dựa trên các tiêu chí lấy từ điểm học phần, kỹ năng, dự án và chứng chỉ. "
        "Điểm tổng hợp = trung bình có trọng số của các tiêu chí."
    )
    results = {}
    details = {}
    for name, criteria in COMPETENCIES.items():
        total, table = score_competency(criteria, gdf, sdf, pdf, cdf)
        details[name] = table
        if total is not None:
            results[name] = total

    if not results:
        st.info("Chưa đủ dữ liệu (theo bộ lọc hiện tại) để đánh giá năng lực.")
    else:
        rank = pd.Series(results).sort_values(ascending=False)

        st.markdown("#### 4.1 Ba nhóm năng lực nổi bật nhất")
        medals = ["🥇", "🥈", "🥉"]
        colors = ["#f59e0b", "#94a3b8", "#b45309"]
        for col, (i, (name, score)) in zip(st.columns(3), enumerate(rank.head(3).items())):
            col.markdown(card(medals[i], f"Hạng {i + 1}", f"{score:.1f}", name, colors[i]), unsafe_allow_html=True)

        st.markdown("#### 4.2 Bảng xếp hạng các nhóm năng lực")
        asc = rank.sort_values()
        bar_colors = ["#cbd5e1"] * len(asc)
        for pos, nm in enumerate(asc.index):
            if nm in rank.head(3).index:
                bar_colors[pos] = colors[list(rank.index).index(nm)]
        fig = go.Figure(
            go.Bar(
                x=asc.values, y=asc.index, orientation="h", marker_color=bar_colors,
                text=[f"{v:.1f}" for v in asc.values], textposition="outside",
                hovertemplate="<b>%{y}</b><br>Điểm tổng hợp: %{x:.1f}<extra></extra>",
            )
        )
        fig.update_layout(title="Xếp hạng năng lực (điểm tổng hợp 0–100)", xaxis=dict(range=[0, 110]))
        show(fig, "t4_rank")

        rank_df = pd.DataFrame({"Hạng": range(1, len(rank) + 1), "Nhóm năng lực": rank.index, "Điểm tổng hợp": rank.values.round(1)})
        st.dataframe(rank_df, hide_index=True)

        if len(rank) >= 3:
            radar(rank.index, {"Điểm tổng hợp": rank.values}, "t4_radar", "Hồ sơ năng lực tổng thể")

        st.markdown("#### 4.3 Tiêu chí đánh giá từng nhóm năng lực")
        pick = st.selectbox("Chọn nhóm năng lực để xem tiêu chí", list(COMPETENCIES.keys()))
        t = details[pick].copy()
        t["Điểm (0-100)"] = t["Điểm (0-100)"].round(1)
        st.dataframe(t, hide_index=True)
        st.caption("Tiêu chí thiếu dữ liệu (hiện *None*) bị bỏ qua và trọng số của các tiêu chí còn lại được chia lại.")

# ============================================================================
# TAB 5 - CHỨNG CHỈ & DỰ ÁN (câu 5)
# ============================================================================
with tab5:
    st.subheader("5. Thống kê chứng chỉ và dự án cá nhân")

    # ---------------- Chứng chỉ ----------------
    st.markdown("### 🏅 Chứng chỉ")
    if cdf.empty:
        st.info("Không có chứng chỉ trong khoảng thời gian đang chọn.")
    else:
        done = cdf[cdf["Trạng thái"] == "Đã đạt"]
        studying = cdf[cdf["Trạng thái"] == "Đang theo học"]
        k1, k2, k3 = st.columns(3)
        k1.metric("Tổng số chứng chỉ đã đạt", len(done))
        k2.metric("Đang theo học", len(studying))
        k3.metric("Số đơn vị cấp", int(done["Đơn vị cấp"].nunique()) if len(done) else 0)

        c1, c2 = st.columns(2)
        if len(done):
            vc = done["Lĩnh vực"].value_counts()
            fig = go.Figure(
                go.Pie(labels=vc.index, values=vc.values, hole=0.5,
                       hovertemplate="%{label}: %{value} chứng chỉ (%{percent})<extra></extra>")
            )
            fig.update_layout(title="Cơ cấu chứng chỉ theo lĩnh vực")
            with c1:
                show(fig, "t5_cert_field")

            yr = done["Ngày đạt"].dropna().dt.year.astype(int).value_counts().sort_index()
            yr_df = pd.DataFrame({"Năm": yr.index.astype(str), "Số chứng chỉ": yr.values})
            fig = px.bar(yr_df, x="Năm", y="Số chứng chỉ", text="Số chứng chỉ", title="Số chứng chỉ theo năm đạt được")
            with c2:
                show(fig, "t5_cert_year")

            iss = done["Đơn vị cấp"].value_counts().sort_values()
            fig = go.Figure(
                go.Bar(x=iss.values, y=iss.index, orientation="h", marker_color="#f59e0b",
                       hovertemplate="<b>%{y}</b><br>%{x} chứng chỉ<extra></extra>")
            )
            fig.update_layout(title="Số chứng chỉ theo đơn vị cấp", height=max(300, 40 * len(iss) + 120))
            show(fig, "t5_cert_issuer")

        st.markdown("**Theo dõi chứng chỉ đã đạt và đang theo học**")
        track = cdf[["Tên chứng chỉ", "Lĩnh vực", "Đơn vị cấp", "Trạng thái", "Ngày đạt"]].copy()
        track["Trạng thái"] = track["Trạng thái"].map({"Đã đạt": "✅ Đã đạt", "Đang theo học": "📖 Đang theo học"})
        track["Ngày đạt"] = track["Ngày đạt"].dt.strftime("%Y-%m-%d").fillna("—")
        st.dataframe(track, hide_index=True)

    st.divider()

    # ---------------- Dự án ----------------
    st.markdown("### 📁 Dự án")
    if pdf.empty:
        st.info("Không có dự án nào cho bộ lọc đang chọn.")
    else:
        today = pd.Timestamp.today().normalize()
        p = pdf.copy()
        p["Kết thúc (hiển thị)"] = p["Kết thúc"].fillna(today)
        p["Thời gian (ngày)"] = (p["Kết thúc (hiển thị)"] - p["Bắt đầu"]).dt.days.clip(lower=0)

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Tổng số dự án", len(p))
        k2.metric("Hoàn thành", int((p["Trạng thái"] == "Hoàn thành").sum()))
        k3.metric("Đang thực hiện", int((p["Trạng thái"] == "Đang thực hiện").sum()))
        k4.metric("Tạm dừng", int((p["Trạng thái"] == "Tạm dừng").sum()))

        c1, c2 = st.columns(2)
        exploded = p.explode("Danh sách công nghệ").dropna(subset=["Danh sách công nghệ"])
        if len(exploded):
            tv = exploded["Danh sách công nghệ"].value_counts().sort_values()
            fig = go.Figure(
                go.Bar(x=tv.values, y=tv.index, orientation="h", marker_color="#0ea5e9",
                       hovertemplate="<b>%{y}</b><br>%{x} dự án<extra></extra>")
            )
            fig.update_layout(title="Số dự án theo công nghệ", height=max(320, 28 * len(tv) + 120))
            with c1:
                show(fig, "t5_proj_tech")

        sv = p["Trạng thái"].value_counts()
        fig = go.Figure(
            go.Pie(labels=sv.index, values=sv.values, hole=0.5,
                   marker=dict(colors=[STATUS_COLORS.get(s, "#94a3b8") for s in sv.index]),
                   hovertemplate="%{label}: %{value} dự án (%{percent})<extra></extra>")
        )
        fig.update_layout(title="Dự án theo trạng thái hoàn thành")
        with c2:
            show(fig, "t5_proj_status")

        fig = px.treemap(p, path=["Lĩnh vực", "Tên dự án"], values="Số dự án", title="Phân bố dự án theo lĩnh vực (Treemap)")
        fig.update_traces(hovertemplate="<b>%{label}</b><br>%{value} dự án<extra></extra>")
        show(fig, "t5_proj_treemap")

        tl = p.sort_values("Bắt đầu")
        fig = px.timeline(
            tl, x_start="Bắt đầu", x_end="Kết thúc (hiển thị)", y="Tên dự án", color="Trạng thái",
            color_discrete_map=STATUS_COLORS, hover_data={"Lĩnh vực": True, "Công nghệ": True, "Thời gian (ngày)": True},
            title="Timeline quá trình thực hiện dự án (dự án chưa kết thúc tính đến hôm nay)",
        )
        fig.update_yaxes(autorange="reversed")
        fig.update_layout(height=max(350, 40 * len(tl) + 150))
        show(fig, "t5_proj_timeline")

        dur = p.sort_values("Thời gian (ngày)")
        fig = px.bar(
            dur, x="Thời gian (ngày)", y="Tên dự án", orientation="h", color="Trạng thái",
            color_discrete_map=STATUS_COLORS, title="Thời gian thực hiện của từng dự án",
        )
        fig.update_layout(height=max(350, 32 * len(dur) + 120))
        show(fig, "t5_proj_duration")

        with st.expander("Xem bảng dự án"):
            tb = p[["Tên dự án", "Lĩnh vực", "Công nghệ", "Trạng thái", "Bắt đầu", "Kết thúc", "Thời gian (ngày)"]].copy()
            tb["Bắt đầu"] = tb["Bắt đầu"].dt.strftime("%Y-%m-%d")
            tb["Kết thúc"] = tb["Kết thúc"].dt.strftime("%Y-%m-%d").fillna("—")
            st.dataframe(tb, hide_index=True)

# ============================================================================
# TAB 6 - BỘ LỌC & TƯƠNG TÁC (câu 6)
# ============================================================================
with tab6:
    st.subheader("6. Bộ lọc và tương tác dashboard")
    st.markdown(
        "Các bộ lọc nằm ở **thanh bên trái**. Khi bạn thay đổi, toàn bộ KPI và biểu đồ ở các tab tự cập nhật. "
        "Rê chuột lên biểu đồ để xem tooltip chi tiết."
    )

    summary = pd.DataFrame(
        [
            ("Năm học", describe_selection(sel_years, all_years), "Điểm học tập (tab 1, 2, 4)"),
            ("Học kỳ", describe_selection(sel_terms, term_options), "Điểm học tập (tab 1, 2, 4)"),
            ("Nhóm kỹ năng", describe_selection(sel_groups, all_groups), "Kỹ năng (tab 1, 3, 4)"),
            ("Lĩnh vực dự án", describe_selection(sel_fields, all_fields), "Dự án (tab 1, 4, 5)"),
            ("Công nghệ", describe_selection(sel_techs, all_techs), "Dự án (tab 1, 4, 5)"),
            ("Khoảng thời gian", f"{d0.date()} → {d1.date()}", "Kỹ năng, dự án, chứng chỉ"),
        ],
        columns=["Bộ lọc", "Đang chọn", "Ảnh hưởng đến"],
    )
    st.markdown("#### Bộ lọc đang áp dụng")
    st.dataframe(summary, hide_index=True)

    counts = pd.DataFrame(
        [
            ("Môn học", len(gdf), len(grades)),
            ("Bản ghi kỹ năng (theo tháng)", len(sdf), len(skills)),
            ("Dự án", len(pdf), len(projects)),
            ("Chứng chỉ", len(cdf), len(certs)),
        ],
        columns=["Dữ liệu", "Sau khi lọc", "Tổng ban đầu"],
    )
    st.markdown("#### Số bản ghi sau khi lọc")
    st.dataframe(counts, hide_index=True)

    st.markdown("#### Đối chiếu với yêu cầu của đề")
    req = pd.DataFrame(
        [
            ("Lọc theo học kỳ hoặc năm học", "Thanh bên: Năm học, Học kỳ (st.multiselect)"),
            ("Lọc dự án theo lĩnh vực hoặc công nghệ", "Thanh bên: Lĩnh vực dự án, Công nghệ sử dụng (st.multiselect)"),
            ("Lọc kỹ năng theo nhóm chuyên môn", "Thanh bên: Nhóm kỹ năng (st.multiselect)"),
            ("Chọn khoảng thời gian theo dõi", "Thanh bên: Từ ngày – đến ngày (st.date_input)"),
            ("KPI và biểu đồ cập nhật khi đổi bộ lọc", "Toàn bộ dữ liệu trong các tab đều lấy từ dữ liệu đã lọc"),
            ("Tooltip khi di chuột", "Plotly hiển thị tooltip (hovertemplate / hover_data) ở mọi biểu đồ"),
            ("KPI dạng thẻ", "Tab 1 (thẻ KPI) và st.metric ở các tab"),
        ],
        columns=["Yêu cầu", "Cách thực hiện trong dashboard"],
    )
    st.table(req)


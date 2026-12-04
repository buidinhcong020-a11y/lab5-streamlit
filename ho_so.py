import pandas as pd
import streamlit as st

# ===== THÔNG TIN CÁ NHÂN (muốn ẩn mục nào thì để trống "") =====
NAME = "Bùi Đình Công"
ROLE = "Sinh viên · Mục tiêu: Data Analyst"
EMAIL = "buidinhcong020@gmail.com"
PHONE = "0337814271"
ADDRESS = "Phú Diễn, Hà Nội"
GITHUB = "https://github.com/buidinhcong020-a11y"

ABOUT = ("Sinh viên Cao đẳng FPT, ngành Xử lý dữ liệu. Đã học Python, Pandas, NumPy, "
         "SQL, Tableau và các môn phân tích, trực quan dữ liệu; có chứng nhận Udemy "
         "về phân tích dữ liệu và trực quan dữ liệu.")

SKILLS = ["Excel", "SQL", "Python", "Data Analysis", "Data Cleaning",
          "Data Visualization", "Pandas", "NumPy", "Matplotlib", "Power BI",
          "DAX", "Tableau"]

GRADES = [
    ("Tin học", 3.50), ("Dự án 1 (XLDL)", 3.25), ("Kỹ năng học tập", 3.25),
    ("Nhập môn Công nghệ thông tin", 3.25), ("Nhập môn xử lý dữ liệu", 3.25),
    ("Phân tích dữ liệu với Pandas", 3.25), ("Phân tích dữ liệu với NumPy", 3.00),
    ("SQL Cơ bản", 3.00), ("Câu chuyện dữ liệu", 2.75),
    ("Dự án mẫu (XLDL)", 2.00), ("Trực quan dữ liệu", 2.00),
]

CERTIFICATES = [
    ("DAT204 - Kho dữ liệu", "11/2026"),
    ("Data Warehouse Fundamentals for Beginners", "11/2026"),
    ("NumPy Masterclass: Python on Data Science &...", "08/2026"),
    ("DAT203 - Phân tích dữ liệu với NumPy", "08/2026"),
    ("Preprocessing Data with NumPy", "07/2026"),
    ("DAT110 - Trực quan dữ liệu nâng cao", "10/2025"),
    ("DAT107 - Câu chuyện dữ liệu", "08/2025"),
    ("The Complete Power BI Practical Course 2025", "06/2025"),
    ("Mastering Data Visualization: Theory and...", "06/2025"),
    ("DAT105 - Phân tích dữ liệu nâng cao", "05/2025"),
    ("DAT106 - Trực quan dữ liệu cơ bản", "05/2025"),
    ("Data Analysis Essentials Using Excel", "04/2025"),
    ("DAT103 - Phân tích dữ liệu cơ bản", "03/2025"),
    ("Workshop in Probability and Statistics", "02/2025"),
    ("DAT102 - Xác suất & Thống kê", "02/2025"),
]


def show_profile():
    st.title("📈 Tổng quan năng lực xử lý dữ liệu")
    st.caption(f"{NAME} · Xử lý dữ liệu")

    with st.container(border=True):
        st.header("👤 Hồ sơ cá nhân")
        about, education, certificates = st.tabs(["Giới thiệu", "Học vấn", "Chứng chỉ"])

        with about:
            show_contact = st.toggle("Hiển thị thông tin liên hệ", value=True,
                                     key="show_contact")
            st.subheader(NAME)
            st.write(f"**{ROLE}**")
            st.write(ABOUT)
            if show_contact:
                if PHONE:
                    st.write(f"📞 **Điện thoại:** {PHONE}")
                if EMAIL:
                    st.write(f"✉️ **Email:** {EMAIL}")
                if ADDRESS:
                    st.write(f"📍 **Địa chỉ:** {ADDRESS}")
            st.write("**Kỹ năng:** " + " · ".join(SKILLS))
            st.link_button("GitHub", GITHUB)

        with education:
            st.subheader("Cao đẳng FPT Polytechnic")
            st.write("Ngành Xử lý dữ liệu · 09/2024 - 04/2027 (dự kiến)")
            average = sum(score for _, score in GRADES) / len(GRADES)
            st.metric("Điểm trung bình 11 môn (thang 4.0, chưa tính tín chỉ)",
                      f"{average:.2f}")
            st.dataframe(pd.DataFrame(GRADES, columns=["Môn học", "Điểm"]),
                         hide_index=True)

        with certificates:
            st.metric("Số chứng chỉ", len(CERTIFICATES))
            st.dataframe(pd.DataFrame(CERTIFICATES, columns=["Chứng chỉ", "Thời gian"]),
                         hide_index=True)

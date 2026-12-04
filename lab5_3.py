import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Năng lực xử lý dữ liệu", layout="wide")

# ===== DỮ LIỆU (điểm 0-100 là số ví dụ, hãy sửa theo năng lực của bạn) =====
# Mỗi kỹ năng: (điểm hiện tại, điểm mục tiêu, điểm trung bình lớp)
GROUPS = {
    "Thu thập dữ liệu": {
        "desc": "Lấy dữ liệu từ website, API và các nguồn khác.",
        "skills": {"Web Scraping": (75, 90, 60), "API": (80, 90, 65),
                   "Data Acquisition": (70, 85, 60)},
    },
    "Data Cleaning": {
        "desc": "Làm sạch, biến đổi và kiểm tra chất lượng dữ liệu.",
        "skills": {"Missing Values": (85, 95, 70), "Data Transformation": (75, 90, 65),
                   "Data Validation": (65, 85, 55)},
    },
    "Phân tích dữ liệu": {
        "desc": "Khám phá dữ liệu để tìm quy luật và mối quan hệ.",
        "skills": {"EDA": (80, 90, 70), "Phân tích thống kê": (65, 85, 60),
                   "Tương quan": (75, 85, 65)},
    },
    "Trực quan hóa dữ liệu": {
        "desc": "Trình bày dữ liệu bằng biểu đồ dễ hiểu.",
        "skills": {"Matplotlib": (80, 90, 70), "Seaborn": (70, 85, 60),
                   "Plotly": (65, 90, 50)},
    },
    "Cơ sở dữ liệu": {
        "desc": "Lưu trữ và truy vấn dữ liệu.",
        "skills": {"SQL": (85, 95, 70), "MySQL": (75, 85, 65),
                   "PostgreSQL": (55, 80, 45)},
    },
    "Machine Learning": {
        "desc": "Xây dựng mô hình dự đoán và phân nhóm.",
        "skills": {"Regression": (70, 85, 55), "Classification": (65, 85, 55),
                   "Clustering": (55, 80, 45)},
    },
}

# Tên đường dữ liệu: (vị trí trong bộ điểm, màu)
SERIES = {
    "Hiện tại": (0, "#1f77b4"),
    "Mục tiêu": (1, "#ff7f0e"),
    "Trung bình lớp": (2, "#2ca02c"),
}

from ho_so import show_profile
show_profile()

# ===== 1. TỔNG QUAN NĂNG LỰC =====
st.header("1. Tổng quan năng lực xử lý dữ liệu")

cols = st.columns(3)
for i, (name, info) in enumerate(GROUPS.items()):
    with cols[i % 3]:
        with st.container(border=True):
            st.subheader(name)
            st.write(info["desc"])
            st.write("**Kỹ năng:** " + ", ".join(info["skills"]))
            st.caption(f"Số lượng kỹ năng: {len(info['skills'])}")

selected = st.selectbox("Chọn nhóm để xem chi tiết", list(GROUPS))
info = GROUPS[selected]
st.info(info["desc"])
st.metric("Số kỹ năng trong nhóm", len(info["skills"]))
for skill, scores in info["skills"].items():
    st.progress(scores[0], text=f"{skill}: {scores[0]}/100")

# ===== 2. BIỂU ĐỒ RADAR =====
st.header("2. Biểu đồ Radar năng lực chuyên môn")

radar_group = st.selectbox("Chọn nhóm kỹ năng cho biểu đồ", ["Tất cả"] + list(GROUPS))
shown = st.multiselect("Bật/tắt dữ liệu để so sánh", list(SERIES),
                       default=["Hiện tại", "Mục tiêu"])

if radar_group == "Tất cả":
    skills = {k: v for g in GROUPS.values() for k, v in g["skills"].items()}
else:
    skills = GROUPS[radar_group]["skills"]

if not shown:
    st.warning("Hãy chọn ít nhất một dữ liệu để hiển thị.")
else:
    labels = list(skills)
    fig = go.Figure()
    for name in shown:
        index, color = SERIES[name]
        values = [skills[s][index] for s in labels]
        # Lặp lại điểm đầu để khép kín đường viền
        fig.add_trace(go.Scatterpolar(
            r=values + values[:1],
            theta=labels + labels[:1],
            name=name,
            fill="toself",
            line_color=color,
        ))
    fig.update_traces(opacity=0.6, mode="lines+markers",
                      hovertemplate="%{theta}: %{r}/100")
    fig.update_layout(
        title=f"Năng lực: {radar_group}",
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        showlegend=True,
        height=600,
    )
    st.plotly_chart(fig)


# ===== 3. LỌC DỰ ÁN THEO CÔNG NGHỆ =====
st.header("3. Dự án xử lý dữ liệu")
st.caption("Các dự án và số liệu dưới đây là ví dụ minh họa, hãy thay bằng dự án thật của bạn.")


def project(name, desc, source, records, attrs, lang, tools, methods, types,
            result, chart_title, x, y):
    return {"name": name, "desc": desc, "source": source, "records": records,
            "attrs": attrs, "Ngôn ngữ": lang, "Công cụ": tools,
            "Phương pháp": methods, "Loại dữ liệu": types, "result": result,
            "chart_title": chart_title, "x": x, "y": y}


PROJECTS = [
    project("Phân tích doanh số bán hàng",
            "Tìm xu hướng doanh số theo tháng.",
            "Bộ dữ liệu mẫu tự tạo: đơn hàng", 5000, 12,
            ["Python", "SQL"], ["Pandas", "Power BI"],
            ["Làm sạch dữ liệu", "EDA"], ["Dữ liệu có cấu trúc", "Chuỗi thời gian"],
            "Doanh số cao nhất vào tháng 4.",
            "Doanh số theo tháng", ["T1", "T2", "T3", "T4", "T5"], [120, 240, 200, 940, 560]),
    project("Phân loại cảm xúc bình luận",
            "Phân loại bình luận thành tích cực, trung tính, tiêu cực.",
            "Bộ dữ liệu mẫu tự tạo: bình luận", 2000, 3,
            ["Python"], ["Pandas", "NumPy"],
            ["Làm sạch dữ liệu", "Machine Learning"], ["Dữ liệu văn bản"],
            "Độ chính xác minh họa 82%.",
            "Số bình luận theo cảm xúc", ["Tích cực", "Trung tính", "Tiêu cực"], [1100, 500, 400]),
    project("Thống kê điểm sinh viên",
            "So sánh điểm trung bình giữa các lớp.",
            "Bộ dữ liệu mẫu tự tạo: bảng điểm", 300, 8,
            ["R"], ["Excel", "Tableau"],
            ["Phân tích thống kê", "EDA"], ["Dữ liệu có cấu trúc"],
            "Lớp B có điểm trung bình cao nhất.",
            "Điểm trung bình theo lớp", ["Lớp A", "Lớp B", "Lớp C"], [6.8, 7.9, 7.2]),
    project("Nhận dạng chữ số viết tay",
            "Dự đoán chữ số từ hình ảnh.",
            "Bộ dữ liệu digits của scikit-learn", 1797, 64,
            ["Python"], ["NumPy"],
            ["Machine Learning"], ["Dữ liệu hình ảnh"],
            "Độ chính xác minh họa 95%.",
            "Độ chính xác theo mô hình (minh họa)", ["KNN", "SVM", "Logistic"], [94, 95, 92]),
]

FILTERS = {
    "Ngôn ngữ": ["Python", "R", "SQL"],
    "Công cụ": ["Pandas", "NumPy", "Excel", "Power BI", "Tableau"],
    "Phương pháp": ["Làm sạch dữ liệu", "EDA", "Phân tích thống kê", "Machine Learning"],
    "Loại dữ liệu": ["Dữ liệu có cấu trúc", "Dữ liệu văn bản",
                     "Chuỗi thời gian", "Dữ liệu hình ảnh"],
}

show_all = st.checkbox("Hiển thị tất cả dự án", value=False)

chosen = {}
for column, (label, options) in zip(st.columns(4), FILTERS.items()):
    with column:
        chosen[label] = st.multiselect(label, options, disabled=show_all)


def match(p):
    # Trong cùng một ô: có 1 lựa chọn là được. Giữa các ô: phải thỏa tất cả.
    for label, values in chosen.items():
        if values and not set(values) & set(p[label]):
            return False
    return True


result = PROJECTS if show_all else [p for p in PROJECTS if match(p)]
st.metric("Số dự án sau khi lọc", len(result))

if not result:
    st.warning("Không có dự án phù hợp. Hãy bỏ bớt điều kiện lọc.")

for p in result:
    with st.container(border=True):
        st.subheader(p["name"])
        left, right = st.columns(2)
        with left:
            st.write("**Mô tả:**", p["desc"])
            st.write("**Nguồn dữ liệu:**", p["source"])
            st.write(f"**Số bản ghi:** {p['records']} | **Số thuộc tính:** {p['attrs']}")
            st.write("**Công nghệ:**", ", ".join(p["Ngôn ngữ"] + p["Công cụ"]))
            st.write("**Phương pháp:**", ", ".join(p["Phương pháp"]))
            st.write("**Loại dữ liệu:**", ", ".join(p["Loại dữ liệu"]))
            st.success("Kết quả: " + p["result"])
        with right:
            chart = go.Figure(go.Bar(x=p["x"], y=p["y"]))
            chart.update_layout(title=p["chart_title"], height=350)
            st.plotly_chart(chart, key=p["name"])


# ===== DỮ LIỆU MẪU (tự tạo ngẫu nhiên, không phải dữ liệu thật) =====
def sales_data():
    rng = np.random.default_rng(1)
    df = pd.DataFrame({
        "Mã đơn": range(1, 201),
        "Tháng": [f"Tháng {m}" for m in rng.integers(1, 6, 200)],
        "Sản phẩm": rng.choice(["Áo", "Quần", "Giày"], 200),
        "Số lượng": rng.integers(1, 8, 200),
        "Doanh thu": rng.integers(100, 1000, 200).astype(float),
    })
    df.loc[::25, "Doanh thu"] = np.nan                       # tạo giá trị thiếu
    return pd.concat([df, df.head(5)], ignore_index=True)    # tạo dòng trùng


def comment_data():
    rng = np.random.default_rng(2)
    samples = {"Tích cực": "Sản phẩm rất tốt", "Trung tính": "Sản phẩm tạm được",
               "Tiêu cực": "Giao hàng chậm, không hài lòng"}
    labels = rng.choice(list(samples), 150, p=[0.55, 0.25, 0.20])
    stars = {"Tích cực": 5, "Trung tính": 3, "Tiêu cực": 1}
    df = pd.DataFrame({
        "Mã": range(1, 151),
        "Bình luận": [samples[x] for x in labels],
        "Cảm xúc": labels,
        "Số sao": [float(stars[x]) for x in labels],
    })
    df.loc[::30, "Số sao"] = np.nan
    return pd.concat([df, df.head(4)], ignore_index=True)


def score_data():
    rng = np.random.default_rng(3)
    hours = rng.uniform(1, 10, 120).round(1)
    df = pd.DataFrame({
        "Mã SV": range(1, 121),
        "Lớp": rng.choice(["Lớp A", "Lớp B", "Lớp C"], 120),
        "Giờ học": hours,
        "Điểm": (4 + 0.5 * hours + rng.normal(0, 0.8, 120)).clip(0, 10).round(1),
    })
    df.loc[::20, "Điểm"] = np.nan
    return pd.concat([df, df.head(3)], ignore_index=True)


DETAILS = {
    "Phân tích doanh số bán hàng": {
        "goal": "Tìm tháng và sản phẩm mang lại doanh thu cao nhất.",
        "problem": "Dữ liệu đơn hàng có giá trị thiếu và dòng trùng.",
        "load": sales_data, "group": "Tháng", "value": "Doanh thu", "agg": "sum",
        "x": "Số lượng", "colab": "", "github": "",
    },
    "Phân tích cảm xúc bình luận": {
        "goal": "Xem tỷ lệ cảm xúc và số sao của khách hàng.",
        "problem": "Cần tổng hợp nhiều bình luận đã được gán nhãn.",
        "load": comment_data, "group": "Cảm xúc", "value": "Số sao", "agg": "count",
        "x": None, "colab": "", "github": "",
    },
    "Thống kê điểm sinh viên": {
        "goal": "So sánh điểm giữa các lớp và xét ảnh hưởng của giờ học.",
        "problem": "Bảng điểm có sinh viên bị thiếu điểm.",
        "load": score_data, "group": "Lớp", "value": "Điểm", "agg": "mean",
        "x": "Giờ học", "colab": "", "github": "",
    },
}
TOOLS = ["Python", "Pandas", "NumPy", "Plotly", "Streamlit"]
AGG_NAMES = {"sum": "Tổng", "count": "Số lượng", "mean": "Trung bình"}


def clean(raw, column):
    df = raw.drop_duplicates().copy()
    df[column] = df[column].fillna(df[column].median())
    return df


# ===== 4. CHI TIẾT DỰ ÁN =====
st.header("4. Chi tiết dự án phân tích dữ liệu")
st.caption("Dữ liệu trong các dự án là dữ liệu mẫu tự tạo, dùng để minh họa.")

name = st.selectbox("Chọn dự án", list(DETAILS))
p = DETAILS[name]
raw = p["load"]()
value, group, x = p["value"], p["group"], p["x"]
df = clean(raw, value)

summary = df.groupby(group)[value].agg(["sum", "count", "mean"]).reset_index()
summary = summary.rename(columns=AGG_NAMES)
main = AGG_NAMES[p["agg"]]
best = summary.loc[summary[main].idxmax()]

tabs = st.tabs(["Bài toán", "Bộ dữ liệu", "Tiền xử lý", "EDA",
                "Trực quan hóa", "Kết quả", "Công cụ"])

with tabs[0]:
    st.write("**Mục tiêu:**", p["goal"])
    st.write("**Vấn đề:**", p["problem"])

with tabs[1]:
    st.write("**Nguồn:** dữ liệu mẫu tạo bằng NumPy")
    st.write(f"**Số dòng:** {raw.shape[0]} | **Số cột:** {raw.shape[1]}")
    st.write("**Kiểu dữ liệu:**")
    st.dataframe(raw.dtypes.astype(str).rename("Kiểu"))
    st.write("**Mẫu dữ liệu (10 dòng đầu):**")
    st.dataframe(raw.head(10))
    st.download_button("Tải dữ liệu CSV", raw.to_csv(index=False).encode("utf-8-sig"),
                       "du_lieu_mau.csv", "text/csv")

with tabs[2]:
    st.write(f"1. Xóa dòng trùng: **{raw.duplicated().sum()}** dòng")
    missing = raw.drop_duplicates()[value].isna().sum()
    st.write(f"2. Điền **{missing}** giá trị thiếu ở cột `{value}` bằng trung vị")
    st.write(f"3. Dữ liệu sau xử lý: **{len(df)}** dòng")

with tabs[3]:
    st.write("**Thống kê mô tả:**")
    st.dataframe(df.describe())
    st.write(f"- Nhóm đứng đầu theo {main.lower()}: **{best[group]}**")
    st.write(f"- Giá trị trung bình của `{value}`: **{df[value].mean():.2f}**")

with tabs[4]:
    # Biểu đồ phân tích: tooltip bằng hover_data của Plotly Express
    bar = px.bar(summary, x=group, y=main, title=f"{main} {value} theo {group}",
                 hover_data={"Tổng": ":.1f", "Số lượng": True, "Trung bình": ":.2f"})
    st.plotly_chart(bar, key="bar")
    if x:
        second = px.scatter(df, x=x, y=value, color=group,
                            title=f"{value} theo {x}",
                            hover_data={df.columns[0]: True, group: True})
    else:
        second = px.pie(summary, names=group, values="Số lượng",
                        title="Tỷ lệ cảm xúc", hover_data=["Trung bình"])
    st.plotly_chart(second, key="second")

with tabs[5]:
    if p["agg"] == "count":
        share = best[main] / len(df)
        st.success(f"Cảm xúc nhiều nhất: {best[group]}, "
                   f"{int(best[main])} bình luận ({share:.0%})")
    else:
        st.success(f"{best[group]} có {main.lower()} {value} cao nhất: {best[main]:,.2f}")
    if x == "Giờ học":
        st.write(f"Hệ số tương quan giữa giờ học và điểm: **{df[x].corr(df[value]):.2f}**")
    st.write("Nhận xét này chỉ đúng với dữ liệu mẫu.")

with tabs[6]:
    st.write(", ".join(TOOLS))
    for label, key in [("Google Colab", "colab"), ("GitHub", "github")]:
        if p[key]:
            st.link_button(label, p[key])
        else:
            st.caption(f"{label}: chưa có liên kết")

# ===== 5. TOOLTIP KHI TƯƠNG TÁC VỚI BIỂU ĐỒ =====
st.header("5. Tooltip trên biểu đồ")
st.caption("Rê chuột vào các điểm hoặc cột để xem thông tin. "
           "Tooltip của biểu đồ phân tích nằm ở tab Trực quan hóa phía trên.")

# 5a. Radar: tên kỹ năng, điểm, mô tả (điểm là số ví dụ)
SKILLS = [
    ("Web Scraping", 75, "Thu thập dữ liệu từ trang web"),
    ("Data Cleaning", 85, "Làm sạch và chuẩn hóa dữ liệu"),
    ("EDA", 80, "Khám phá đặc điểm của dữ liệu"),
    ("Plotly", 65, "Vẽ biểu đồ tương tác"),
    ("SQL", 85, "Truy vấn cơ sở dữ liệu"),
    ("Machine Learning", 65, "Xây dựng mô hình dự đoán"),
]
labels = [s[0] for s in SKILLS]
scores = [s[1] for s in SKILLS]
notes = [s[2] for s in SKILLS]

radar = go.Figure(go.Scatterpolar(
    r=scores + scores[:1],
    theta=labels + labels[:1],
    customdata=notes + notes[:1],
    fill="toself",
    mode="lines+markers",
    hovertemplate="<b>%{theta}</b><br>Đánh giá: %{r}/100<br>"
                  "Mô tả: %{customdata}<extra></extra>",
))
radar.update_layout(title="Năng lực chuyên môn",
                    polar=dict(radialaxis=dict(range=[0, 100])))
st.plotly_chart(radar, key="radar")

# 5b. Biểu đồ dự án: tên, công nghệ, chỉ số chính
names, rows, info = [], [], []
for title, item in DETAILS.items():
    data = item["load"]()
    names.append(title)
    rows.append(len(data))
    info.append([", ".join(TOOLS), data.shape[1],
                 int(data.duplicated().sum()), int(data[item["value"]].isna().sum())])

projects_chart = go.Figure(go.Bar(
    x=names, y=rows, customdata=info,
    hovertemplate="<b>%{x}</b><br>Công nghệ: %{customdata[0]}<br>"
                  "Số bản ghi: %{y}<br>Số thuộc tính: %{customdata[1]}<br>"
                  "Dòng trùng: %{customdata[2]}<br>"
                  "Ô thiếu: %{customdata[3]}<extra></extra>",
))
projects_chart.update_layout(title="Số bản ghi của từng dự án",
                             yaxis_title="Số bản ghi")
st.plotly_chart(projects_chart, key="projects")

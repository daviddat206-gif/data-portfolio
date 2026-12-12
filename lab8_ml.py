"""
lab8_ml.py - Trang "Lab 8 - Học máy và trực quan hóa kết quả" cho CV online (Streamlit).

Bài 1-4 chạy trực tiếp trong app (dữ liệu mô phỏng / Iris).
Bài 5 (giá nhà Kaggle) đọc file house_price_results.json do notebook house_price_ml.ipynb xuất ra.

Cần thêm vào requirements.txt:  scikit-learn
Để file này và house_price_results.json cùng thư mục với app.py (không cần thư mục con).
"""
import json
import os

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

HERE = os.path.dirname(os.path.abspath(__file__))
RESULT_FILE = os.path.join(HERE, "house_price_results.json")

# ✏️ Viết nhận xét của riêng bạn về kết quả Bài 5 ở đây (hiện ở cuối Bài 5). Để chuỗi rỗng "" nếu chưa viết.
NHAN_XET = ""

FEATURE_VI = {
    "area_sqft": "Diện tích (sqft)", "bathroom": "Số phòng tắm", "balcony": "Ban công",
    "parking": "Chỗ đỗ xe", "floor_no": "Tầng", "total_floors": "Tổng số tầng",
    "bhk": "Số phòng ngủ (BHK)", "location_grp": "Vị trí", "status": "Tình trạng",
    "transaction": "Loại giao dịch", "furnishing": "Nội thất", "facing": "Hướng nhà",
    "ownership": "Hình thức sở hữu",
}
PRICE_LABELS = ["Giá thấp (0)", "Giá cao (1)"]


# ---------------------------------------------------------------------------
# Hàm vẽ dùng chung
# ---------------------------------------------------------------------------
def _cm_fig(cm, labels, title, colorscale="Blues", height=380):
    fig = px.imshow(np.asarray(cm), x=labels, y=labels, text_auto=True, aspect="equal",
                    color_continuous_scale=colorscale, title=title,
                    labels=dict(x="Nhãn dự đoán", y="Nhãn thực tế", color="Số lượng"))
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=50, b=10), coloraxis_showscale=False)
    return fig


def _boundary_fig(predict, X, y, xlab, ylab, title, names=("Lớp 0", "Lớp 1"), n=140):
    """Vẽ vùng quyết định (decision boundary) + các điểm dữ liệu."""
    px_pad = (X[:, 0].max() - X[:, 0].min()) * 0.05 + 1e-9
    py_pad = (X[:, 1].max() - X[:, 1].min()) * 0.05 + 1e-9
    gx = np.linspace(X[:, 0].min() - px_pad, X[:, 0].max() + px_pad, n)
    gy = np.linspace(X[:, 1].min() - py_pad, X[:, 1].max() + py_pad, n)
    xx, yy = np.meshgrid(gx, gy)
    Z = predict(np.c_[xx.ravel(), yy.ravel()]).reshape(xx.shape)

    fig = go.Figure()
    fig.add_trace(go.Heatmap(x=gx, y=gy, z=Z, showscale=False, opacity=0.45, hoverinfo="skip",
                             colorscale=[[0, "#9ecae1"], [1, "#fcae91"]], zmin=0, zmax=1))
    for cls, color in ((0, "#2171b5"), (1, "#cb181d")):
        m = y == cls
        fig.add_trace(go.Scatter(x=X[m, 0], y=X[m, 1], mode="markers", name=names[cls],
                                 marker=dict(color=color, size=7, line=dict(width=1, color="black"))))
    fig.update_layout(title=title, xaxis_title=xlab, yaxis_title=ylab, height=470,
                      margin=dict(l=10, r=10, t=50, b=10), legend=dict(orientation="h", y=-0.2))
    return fig


# ---------------------------------------------------------------------------
# Bài 1 - Confusion matrix từ y_true / y_pred
# ---------------------------------------------------------------------------
def _bai1():
    st.markdown("**Đề:** trực quan hóa confusion matrix tạo từ hai mảng `y_true` và `y_pred`.")
    y_true = np.array([0, 1, 0, 1, 1, 0, 0, 1, 0, 1])
    y_pred = np.array([0, 1, 0, 1, 0, 1, 0, 1, 0, 1])
    cm = confusion_matrix(y_true, y_pred)
    c1, c2 = st.columns([1, 1])
    c1.plotly_chart(_cm_fig(cm, ["0", "1"], "Confusion Matrix"), key="lab8_b1_cm")
    with c2:
        st.write("Nhãn thực tế `y_true`:", y_true.tolist())
        st.write("Nhãn dự đoán `y_pred`:", y_pred.tolist())
        tn, fp, fn, tp = cm.ravel()
        st.metric("Độ chính xác (Accuracy)", f"{(tp + tn) / cm.sum():.0%}")
        st.caption(f"Đúng: {tn} nhãn 0 + {tp} nhãn 1. Sai: {fp} nhãn 0 bị đoán thành 1 và {fn} nhãn 1 bị đoán thành 0.")


# ---------------------------------------------------------------------------
# Bài 2 - Confusion matrix cho Iris
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def _iris_cm():
    iris = load_iris()
    X_train, X_test, y_train, y_test = train_test_split(iris.data, iris.target, test_size=0.2, random_state=42)
    model = LogisticRegression(max_iter=200).fit(X_train, y_train)
    y_pred = model.predict(X_test)
    return confusion_matrix(y_test, y_pred), list(iris.target_names), float((y_pred == y_test).mean())


def _bai2():
    st.markdown("**Đề:** trực quan hóa confusion matrix từ bộ dữ liệu phân loại Iris (Logistic Regression, 80% huấn luyện / 20% kiểm tra).")
    cm, names, acc = _iris_cm()
    c1, c2 = st.columns([1, 1])
    c1.plotly_chart(_cm_fig(cm, names, "Confusion Matrix - Iris", height=420), key="lab8_b2_cm")
    with c2:
        st.metric("Độ chính xác (Accuracy)", f"{acc:.1%}")
        st.caption("Các số trên đường chéo là số mẫu dự đoán đúng của từng loài hoa.")


# ---------------------------------------------------------------------------
# Bài 3 - Chọn vận động viên (decision boundary hình tròn)
# ---------------------------------------------------------------------------
def _bai3():
    st.markdown("**Đề:** chọn vận động viên phù hợp dựa trên chiều cao và cân nặng, vẽ đường biên quyết định.")
    seed = st.number_input("Seed ngẫu nhiên", min_value=0, max_value=9999, value=0, step=1, key="lab8_b3_seed")
    rng = np.random.default_rng(int(seed))
    height = rng.normal(175, 10, 100)
    weight = rng.normal(70, 5, 100)
    selected = (height - 160) ** 2 + (weight - 60) ** 2 < 100

    theta = np.linspace(0, 2 * np.pi, 200)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=height[~selected], y=weight[~selected], mode="markers", name="Không chọn",
                             marker=dict(color="#2171b5", size=8, line=dict(width=1, color="black"))))
    fig.add_trace(go.Scatter(x=height[selected], y=weight[selected], mode="markers", name="Được chọn",
                             marker=dict(color="#cb181d", size=9, line=dict(width=1, color="black"))))
    fig.add_trace(go.Scatter(x=160 + 10 * np.cos(theta), y=60 + 10 * np.sin(theta), mode="lines",
                             name="Đường biên quyết định", line=dict(color="black", dash="dash")))
    fig.update_layout(title="Quyết định chọn vận động viên", xaxis_title="Chiều cao (cm)",
                      yaxis_title="Cân nặng (kg)", height=470, margin=dict(l=10, r=10, t=50, b=10),
                      legend=dict(orientation="h", y=-0.2))
    c1, c2 = st.columns([2, 1])
    c1.plotly_chart(fig, key="lab8_b3_fig")
    with c2:
        st.metric("Được chọn", f"{int(selected.sum())} / 100")
        st.caption("Điều kiện chọn: (chiều cao - 160)² + (cân nặng - 60)² < 100, tức nằm trong hình tròn tâm (160 cm, 60 kg), bán kính 10.")


# ---------------------------------------------------------------------------
# Bài 4 - SVM decision boundary
# ---------------------------------------------------------------------------
def _bai4():
    st.markdown("**Đề:** phân loại khu vực dựa trên mật độ dân số, tỷ lệ tội phạm và khoảng cách đến trung tâm thương mại (SVM).")
    c1, c2 = st.columns(2)
    kernel = c1.selectbox("Kernel", ["linear", "rbf"], key="lab8_b4_kernel")
    C = c2.select_slider("Tham số C", options=[0.1, 1, 10, 100], value=10, key="lab8_b4_C")

    rs = np.random.RandomState(0)
    n = 100
    pop = rs.normal(50, 10, n)
    crime = rs.normal(10, 5, n)
    dist = rs.normal(5, 2, n)
    labels = np.where((pop > 45) & (crime > 10) & (dist < 5), 1, 0)

    X = np.column_stack((pop, crime))
    X_train, y_train, X_test, y_test = X[:80], labels[:80], X[80:], labels[80:]
    if len(set(y_train)) < 2:
        st.warning("Dữ liệu huấn luyện chỉ có một lớp, không thể huấn luyện SVM.")
        return
    model = SVC(kernel=kernel, C=C).fit(X_train, y_train)
    acc = float((model.predict(X_test) == y_test).mean())

    fig = _boundary_fig(model.predict, X_train, y_train, "Population Density", "Crime Rate",
                        f"Decision Boundary with SVM ({kernel}, C={C})", names=("Lớp 0", "Lớp 1"))
    fig.add_trace(go.Scatter(x=X_test[:, 0], y=X_test[:, 1], mode="markers", name="Tập kiểm tra",
                             marker=dict(symbol="square", size=10, color=np.where(y_test == 1, "#cb181d", "#2171b5"),
                                         line=dict(width=1.5, color="black"))))
    left, right = st.columns([2, 1])
    left.plotly_chart(fig, key="lab8_b4_fig")
    with right:
        st.metric("Accuracy trên tập kiểm tra (20 mẫu)", f"{acc:.0%}")
        st.caption("Nhãn = 1 khi mật độ dân số > 45, tỷ lệ tội phạm > 10 và khoảng cách < 5. "
                   "Mô hình chỉ dùng 2 đặc trưng đầu nên chỉ học được một phần quy luật.")


# ---------------------------------------------------------------------------
# Bài 5 - Giá nhà Kaggle
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def _load_house(mtime):
    with open(RESULT_FILE, encoding="utf-8") as fh:
        return json.load(fh)


def _bai5():
    st.markdown("**Đề (giảng viên giao thêm):** dùng dữ liệu giá nhà trên Kaggle "
                "([House Price](https://www.kaggle.com/datasets/juhibhojani/house-price)), "
                "dùng AI viết mã học máy và trình bày các biểu đồ phù hợp theo kết quả.")
    if not os.path.exists(RESULT_FILE):
        st.info("Chưa có file house_price_results.json. Chạy notebook house_price_ml.ipynb, tải file kết quả về "
                "và upload vào repo GitHub (cùng chỗ với app.py).")
        return
    d = _load_house(os.path.getmtime(RESULT_FILE))
    meta, metrics = d["meta"], pd.DataFrame(d["metrics"]).set_index("Mô hình")

    k1, k2, k3 = st.columns(3)
    k1.metric("Số căn nhà sau làm sạch", f"{meta['n_rows']:,}")
    k2.metric("Giá trung vị (chia nhóm)", f"{meta['median_lakh']:.0f} lakh")
    k3.metric("Mô hình tốt nhất (F1)", meta["best"])
    st.caption("Bài toán: phân loại mỗi căn nhà là Giá cao (1) hoặc Giá thấp (0) theo trung vị giá. "
               "1 lakh = 100.000 rupee. Chia 80% huấn luyện / 20% kiểm tra.")

    st.markdown("##### 1. So sánh các mô hình")
    c1, c2 = st.columns([1, 1])
    show = metrics[["Accuracy", "Precision", "Recall", "F1", "ROC-AUC"]].round(3)
    c1.dataframe(show)
    long = show.reset_index().melt(id_vars="Mô hình", var_name="Chỉ số", value_name="Giá trị")
    bar = px.bar(long[long["Chỉ số"] != "ROC-AUC"], x="Mô hình", y="Giá trị", color="Chỉ số", barmode="group",
                 title="Accuracy, Precision, Recall, F1")
    bar.update_layout(height=360, margin=dict(l=10, r=10, t=50, b=10), yaxis_range=[0, 1])
    c2.plotly_chart(bar, key="lab8_b5_bar")

    st.markdown("##### 2. Confusion matrix")
    cols = st.columns(len(d["confusion"]))
    for col, (name, cm) in zip(cols, d["confusion"].items()):
        col.plotly_chart(_cm_fig(cm, PRICE_LABELS, name, height=340), key=f"lab8_b5_cm_{name}")

    st.markdown("##### 3. Đường ROC và đặc trưng quan trọng")
    r1, r2 = st.columns(2)
    roc = go.Figure()
    for name, v in d["roc"].items():
        roc.add_trace(go.Scatter(x=v["fpr"], y=v["tpr"], mode="lines", name=f"{name} (AUC = {v['auc']:.3f})"))
    roc.add_trace(go.Scatter(x=[0, 1], y=[0, 1], mode="lines", name="Ngẫu nhiên", line=dict(color="gray", dash="dash")))
    roc.update_layout(title="Đường ROC", xaxis_title="False Positive Rate", yaxis_title="True Positive Rate",
                      height=400, margin=dict(l=10, r=10, t=50, b=10), legend=dict(orientation="h", y=-0.25))
    r1.plotly_chart(roc, key="lab8_b5_roc")

    imp = pd.DataFrame(d["importance"])
    imp["Đặc trưng"] = imp["feature"].map(FEATURE_VI).fillna(imp["feature"])
    imp = imp.sort_values("value")
    fig_imp = px.bar(imp, x="value", y="Đặc trưng", orientation="h", title=f"Mức độ quan trọng ({meta['best']})",
                     labels={"value": "Giảm điểm F1 khi xáo trộn đặc trưng"})
    fig_imp.update_layout(height=400, margin=dict(l=10, r=10, t=50, b=10))
    r2.plotly_chart(fig_imp, key="lab8_b5_imp")

    st.markdown("##### 4. Decision boundary (diện tích và số phòng tắm)")
    pts = np.array(d["boundary_points"], dtype=float)
    X, y = pts[:, :2], pts[:, 2].astype(int)
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42)
    b1, b2 = st.columns(2)
    rng = np.random.RandomState(0)
    for col, (title, kernel) in zip((b1, b2), (("SVM tuyến tính (linear)", "linear"), ("SVM RBF", "rbf"))):
        clf = make_pipeline(StandardScaler(), SVC(kernel=kernel, C=10)).fit(Xtr, ytr)
        acc = float(clf.score(Xte, yte))
        jitter = np.c_[np.zeros(len(Xtr)), rng.uniform(-0.12, 0.12, len(Xtr))]
        fig = _boundary_fig(clf.predict, Xtr + jitter, ytr, "Diện tích (sqft)", "Số phòng tắm",
                            f"{title} - Accuracy = {acc:.3f}", names=("Giá thấp", "Giá cao"))
        col.plotly_chart(fig, key=f"lab8_b5_bd_{kernel}")

    st.markdown("##### 5. Nhận xét")
    best = metrics["F1"].idxmax()
    worst = metrics["F1"].idxmin()
    top3 = imp.sort_values("value", ascending=False).head(3)["Đặc trưng"].tolist()
    st.markdown(
        f"- Mô hình tốt nhất theo F1 là **{best}** (F1 = {metrics.loc[best, 'F1']:.3f}, "
        f"Accuracy = {metrics.loc[best, 'Accuracy']:.3f}); thấp nhất là **{worst}** (F1 = {metrics.loc[worst, 'F1']:.3f}).\n"
        f"- Ba đặc trưng ảnh hưởng nhiều nhất đến việc một căn nhà thuộc nhóm giá cao: **{', '.join(top3)}**."
    )
    if NHAN_XET.strip():
        st.markdown(NHAN_XET)
    st.caption("Mã học máy do AI hỗ trợ viết, chạy trên Google Colab (notebook house_price_ml.ipynb).")


# ---------------------------------------------------------------------------
def render(embedded=False):
    """embedded=True: dùng bên trong trang chi tiết dự án (không in tiêu đề lớn)."""
    if not embedded:
        st.header("11. Lab 8 - Học máy và trực quan hóa kết quả")
    st.caption("Gồm 5 bài: confusion matrix, phân loại Iris, decision boundary và bài giá nhà Kaggle.")
    t1, t2, t3, t4, t5 = st.tabs(["Bài 1", "Bài 2", "Bài 3", "Bài 4", "Bài 5 - Giá nhà Kaggle"])
    with t1:
        _bai1()
    with t2:
        _bai2()
    with t3:
        _bai3()
    with t4:
        _bai4()
    with t5:
        _bai5()


if __name__ == "__main__":
    st.set_page_config(page_title="Lab 8 - Trần Đình Đạt", layout="wide")
    render()

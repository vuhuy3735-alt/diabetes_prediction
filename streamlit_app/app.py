"""Giao diện Streamlit — Hệ thống dự đoán nguy cơ tiểu đường.

Cách chạy (từ thư mục gốc SourceCode/):
    streamlit run streamlit_app/app.py

Yêu cầu:
    - Đã cài: pip install streamlit pymongo pandas joblib scikit-learn
    - Đã chạy loader/load_to_mongo.py để nạp dữ liệu vào MongoDB
    - Đã có model.pkl (chạy module3_du_doan/prototype_train_predict.py)
      và copy vào cùng thư mục với app.py, hoặc sửa MODEL_PATH bên dưới
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import MONGO_URI, DB_NAME, COLL_PATIENTS, COLL_DIST_STATS, COLL_RISK_RANK

import streamlit as st
import pandas as pd
import joblib
from pymongo import MongoClient

st.set_page_config(page_title="Dự đoán nguy cơ tiểu đường", layout="wide")


@st.cache_resource
def ket_noi_mongo():
    return MongoClient(MONGO_URI)[DB_NAME]


@st.cache_resource
def tai_model():
    duong_dan = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model.pkl")
    if not os.path.exists(duong_dan):
        return None
    return joblib.load(duong_dan)


db = ket_noi_mongo()

tab_du_doan, tab_thong_ke, tab_tim_kiem = st.tabs([" Dự đoán", " Thống kê", "Tìm kiếm"])

# ============================================================
# TAB 1: DỰ ĐOÁN
# ============================================================
with tab_du_doan:
    st.header("Dự đoán nguy cơ mắc tiểu đường")

    model = tai_model()
    if model is None:
        st.warning(
            "Chưa tìm thấy model.pkl. Chạy "
            "`python3 module3_du_doan/prototype_train_predict.py profiles.jsonl model.pkl` "
            "rồi copy model.pkl vào thư mục streamlit_app/."
        )
    else:
        col1, col2 = st.columns(2)
        with col1:
            gender = st.selectbox("Giới tính", ["Female", "Male", "Other"])
            age = st.number_input("Tuổi", min_value=0.0, max_value=120.0, value=40.0)
            hypertension = st.selectbox("Cao huyết áp", ["Không", "Có"])
            heart_disease = st.selectbox("Bệnh tim", ["Không", "Có"])
        with col2:
            smoking_history = st.selectbox(
                "Hút thuốc",
                ["never", "No Info", "current", "former", "not current", "ever"],
            )
            bmi = st.number_input("BMI", min_value=0.0, max_value=100.0, value=25.0)
            hba1c = st.number_input("HbA1c (%)", min_value=0.0, max_value=20.0, value=5.5)
            glucose = st.number_input("Đường huyết (mg/dL)", min_value=0.0, max_value=500.0, value=100.0)

        if st.button("Dự đoán", type="primary"):
            mau = pd.DataFrame([{
                "age": age, "bmi": bmi, "HbA1c_level": hba1c, "blood_glucose_level": glucose,
                "hypertension": 1.0 if hypertension == "Có" else 0.0,
                "heart_disease": 1.0 if heart_disease == "Có" else 0.0,
                "gender": gender, "smoking_history": smoking_history,
            }])
            xac_suat = model.predict_proba(mau)[0][1]
            du_doan = model.predict(mau)[0]

            if du_doan == 1:
                st.error(f"⚠️ Có nguy cơ mắc tiểu đường — xác suất {xac_suat*100:.1f}%")
            else:
                st.success(f"✅ Không có nguy cơ mắc tiểu đường — xác suất {xac_suat*100:.1f}%")
            st.caption(
                "Đây là kết quả từ mô hình thống kê, không thay thế chẩn đoán y khoa. "
                "Vui lòng tham khảo ý kiến bác sĩ để được tư vấn chính xác."
            )

# ============================================================
# TAB 2: THỐNG KÊ
# ============================================================
with tab_thong_ke:
    st.header("Thống kê phân bố & xếp hạng yếu tố nguy cơ")

    du_lieu_thong_ke = list(db[COLL_DIST_STATS].find({}, {"_id": 0}))
    if not du_lieu_thong_ke:
        st.warning("Chưa có dữ liệu. Chạy loader/load_to_mongo.py trước.")
    else:
        df_stats = pd.DataFrame(du_lieu_thong_ke)
        cac_chi_so = sorted(df_stats["chi_so"].unique())
        chi_so_chon = st.selectbox("Chọn chỉ số để xem phân bố", cac_chi_so)

        df_hien_thi = df_stats[df_stats["chi_so"] == chi_so_chon].set_index("nhom")
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Số người theo nhóm")
            st.bar_chart(df_hien_thi["so_nguoi"])
        with col2:
            st.subheader("Tỷ lệ mắc bệnh (%) theo nhóm")
            st.bar_chart(df_hien_thi["ty_le_mac"])

        st.dataframe(df_hien_thi, use_container_width=True)

    st.divider()
    st.subheader("Xếp hạng chỉ số tách biệt rõ nhất")
    du_lieu_xep_hang = list(db[COLL_RISK_RANK].find({}, {"_id": 0}).sort("hang", 1))
    if du_lieu_xep_hang:
        st.dataframe(pd.DataFrame(du_lieu_xep_hang), use_container_width=True, hide_index=True)
    else:
        st.warning("Chưa có dữ liệu xếp hạng.")

# ============================================================
# TAB 3: TÌM KIẾM
# ============================================================
with tab_tim_kiem:
    st.header("Tìm kiếm bệnh nhân theo chỉ số")

    with st.sidebar:
        st.subheader("Bộ lọc")
        f_gender = st.multiselect("Giới tính", ["Female", "Male", "Other"])
        f_age = st.slider("Khoảng tuổi", 0, 120, (0, 120))
        f_hypertension = st.selectbox("Cao huyết áp", ["Tất cả", "Có", "Không"])
        f_heart = st.selectbox("Bệnh tim", ["Tất cả", "Có", "Không"])
        f_smoking = st.multiselect(
            "Hút thuốc", ["never", "No Info", "current", "former", "not current", "ever"]
        )
        f_bmi = st.slider("Khoảng BMI", 0.0, 80.0, (0.0, 80.0))
        f_hba1c = st.slider("Khoảng HbA1c (%)", 0.0, 20.0, (0.0, 20.0))
        f_glucose = st.slider("Khoảng đường huyết", 0, 400, (0, 400))
        f_diabetes = st.selectbox("Kết quả tiểu đường", ["Tất cả", "Có", "Không"])

    truy_van = {
        "age": {"$gte": f_age[0], "$lte": f_age[1]},
        "bmi": {"$gte": f_bmi[0], "$lte": f_bmi[1]},
        "HbA1c_level": {"$gte": f_hba1c[0], "$lte": f_hba1c[1]},
        "blood_glucose_level": {"$gte": f_glucose[0], "$lte": f_glucose[1]},
    }
    if f_gender:
        truy_van["gender"] = {"$in": f_gender}
    if f_smoking:
        truy_van["smoking_history"] = {"$in": f_smoking}
    if f_hypertension != "Tất cả":
        truy_van["hypertension"] = 1 if f_hypertension == "Có" else 0
    if f_heart != "Tất cả":
        truy_van["heart_disease"] = 1 if f_heart == "Có" else 0
    if f_diabetes != "Tất cả":
        truy_van["diabetes"] = 1 if f_diabetes == "Có" else 0

    ket_qua = list(db[COLL_PATIENTS].find(truy_van, {"_id": 0}).limit(500))
    st.write(f"Tìm thấy **{db[COLL_PATIENTS].count_documents(truy_van)}** bệnh nhân "
             f"(hiển thị tối đa 500 dòng đầu)")
    if ket_qua:
        st.dataframe(pd.DataFrame(ket_qua), use_container_width=True)

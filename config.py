"""Cấu hình chung cho loader và giao diện Streamlit.

Sửa MONGO_URI nếu MongoDB của em chạy ở địa chỉ khác (ví dụ MongoDB Atlas).
"""

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "diabetes_db"

COLL_PATIENTS = "patients_clean"     # output của validate_clean (module 1)
COLL_DIST_STATS = "dist_stats"       # output của dist_stats (module 2)
COLL_RISK_RANK = "risk_rank"         # output của risk_rank (module 2)

MODEL_PATH = "model.pkl"             # model đã train, xem module3_du_doan/prototype_train_predict.py

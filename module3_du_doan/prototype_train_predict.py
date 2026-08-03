#!/usr/bin/env python3
"""Prototype kiem chung logic Module 3 (TRAIN_PREDICT) bang scikit-learn.

Muc dich: xac minh dung logic (encode, chia train/test theo profile,
tinh sample_weight, danh gia) TRUOC KHI viet ban PySpark that - vi
sandbox nay khong co PySpark de test truc tiep.

Input: profiles_v2.jsonl - output cua job GROUP_SIGNATURE (Module 1),
    da khu trung theo 8 chi so, moi dong co them duplicate_count.

Output: in ra chi so danh gia (Accuracy, Precision, Recall, F1) tren
    tap test, VA luu model huan luyen tren TOAN BO du lieu ra model.pkl
    (giao dien Streamlit doc file nay de du doan).

Cach dung:
    python3 prototype_train_predict.py profiles_v2.jsonl model.pkl
"""
import sys
import json
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

SO_CHI_SO = ["age", "bmi", "HbA1c_level", "blood_glucose_level"]
NHI_PHAN_CO_SAN = ["hypertension", "heart_disease"]
PHAN_LOAI = ["gender", "smoking_history"]


def doc_du_lieu(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    df = pd.DataFrame(rows)
    for c in SO_CHI_SO + NHI_PHAN_CO_SAN:
        df[c] = df[c].astype(float)
    df["diabetes"] = df["diabetes"].astype(int)
    return df


def tao_pipeline():
    tien_xu_ly = ColumnTransformer([
        ("so", StandardScaler(), SO_CHI_SO),
        ("nhi_phan", "passthrough", NHI_PHAN_CO_SAN),
        ("phan_loai", OneHotEncoder(handle_unknown="ignore"), PHAN_LOAI),
    ])
    return Pipeline([
        ("tien_xu_ly", tien_xu_ly),
        ("model", LogisticRegression(max_iter=1000, class_weight="balanced")),
    ])


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "profiles_v2.jsonl"
    model_path = sys.argv[2] if len(sys.argv) > 2 else "model.pkl"

    df = doc_du_lieu(path)
    print(f"Đọc {len(df)} profile duy nhất")

    X = df[SO_CHI_SO + NHI_PHAN_CO_SAN + PHAN_LOAI]
    y = df["diabetes"]
    w = df["duplicate_count"].astype(float)

    # --- buoc 1: chia train/test de danh gia model khach quan ---
    X_train, X_test, y_train, y_test, w_train, w_test = train_test_split(
        X, y, w, test_size=0.2, random_state=42, stratify=y
    )
    print(f"Train: {len(X_train)} · Test: {len(X_test)}")

    pipeline_danh_gia = tao_pipeline()
    # sample_weight = duplicate_count: benh nhan dai dien cho nhieu ho so
    # trung nhau se duoc tinh trong so cao hon khi hoc
    pipeline_danh_gia.fit(X_train, y_train, model__sample_weight=w_train)
    y_pred = pipeline_danh_gia.predict(X_test)

    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred)
    rec = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)

    print("\n=== Kết quả đánh giá (trên tập test, 20%) ===")
    print(f"Accuracy : {acc:.4f}")
    print(f"Precision: {prec:.4f}")
    print(f"Recall   : {rec:.4f}")
    print(f"F1       : {f1:.4f}")

    # --- buoc 2: huan luyen lai tren TOAN BO du lieu de lay model cuoi cung ---
    # (dung cho du doan thuc te - khong danh gia bang model nay)
    pipeline_cuoi = tao_pipeline()
    pipeline_cuoi.fit(X, y, model__sample_weight=w)
    joblib.dump(pipeline_cuoi, model_path)
    print(f"\nĐã lưu model (huấn luyện trên toàn bộ dữ liệu) vào {model_path}")


if __name__ == "__main__":
    main()

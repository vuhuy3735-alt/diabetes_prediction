#!/usr/bin/env python3
"""Job TRAIN_PREDICT (Module 3) — PySpark ML.

QUAN TRỌNG: file này CHƯA được chạy thử trong sandbox của Claude vì
môi trường không có PySpark cài sẵn và không có mạng để cài. Logic
bên dưới mirror ĐÚNG những gì đã kiểm chứng chạy thật ở
prototype_train_predict.py (scikit-learn, cùng thư mục) — nhưng em
cần tự chạy file này trên máy có cài Spark để xác nhận lần cuối
trước khi đưa vào báo cáo.

Input: profiles.jsonl - output của job GROUP_SIGNATURE (Module 1),
    mỗi dòng có duplicate_count (số hồ sơ trùng theo 8 chỉ số).

Nằm NGOÀI phạm vi Concept 1 (không phải Hadoop Streaming) — quyết
định đã thống nhất: Module 3 dùng Spark ML riêng vì huấn luyện cần
nhìn toàn bộ dữ liệu cùng lúc, không hợp với MapReduce theo key độc lập.

Cách dùng:
    spark-submit train_predict_spark.py profiles.jsonl model_output/
"""
import sys

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, when
from pyspark.sql.types import DoubleType, IntegerType
from pyspark.ml import Pipeline
from pyspark.ml.feature import StringIndexer, OneHotEncoder, VectorAssembler, StandardScaler
from pyspark.ml.classification import LogisticRegression
from pyspark.ml.evaluation import MulticlassClassificationEvaluator

SO_CHI_SO = ["age", "bmi", "HbA1c_level", "blood_glucose_level"]
NHI_PHAN_CO_SAN = ["hypertension", "heart_disease"]
PHAN_LOAI = ["gender", "smoking_history"]


def main():
    input_path = sys.argv[1] if len(sys.argv) > 1 else "profiles.jsonl"
    output_path = sys.argv[2] if len(sys.argv) > 2 else "model_output"

    spark = SparkSession.builder.appName("TRAIN_PREDICT").getOrCreate()

    df = spark.read.json(input_path)
    for c in SO_CHI_SO + NHI_PHAN_CO_SAN:
        df = df.withColumn(c, col(c).cast(DoubleType()))
    df = df.withColumn("diabetes", col("diabetes").cast(IntegerType()))
    df = df.withColumn("duplicate_count", col("duplicate_count").cast(DoubleType()))

    print(f"Đọc {df.count()} profile duy nhất")

    # --- tinh trong so can bang lop (giong class_weight='balanced' ben sklearn) ---
    tong = df.count()
    dem_mac = df.filter(col("diabetes") == 1).count()
    dem_khong_mac = tong - dem_mac
    w_mac = tong / (2.0 * dem_mac)
    w_khong_mac = tong / (2.0 * dem_khong_mac)

    df = df.withColumn(
        "class_weight",
        when(col("diabetes") == 1, w_mac).otherwise(w_khong_mac),
    )
    # sample_weight cuoi cung = so ho so trung (duplicate_count) x trong so can bang lop
    df = df.withColumn("sample_weight", col("duplicate_count") * col("class_weight"))

    # --- chia train/test co phan tang theo nhan (giong stratify=y ben sklearn) ---
    train_df = df.sampleBy("diabetes", fractions={0: 0.8, 1: 0.8}, seed=42)
    test_df = df.join(train_df.select("patient_id"), on="patient_id", how="left_anti")

    print(f"Train: {train_df.count()} · Test: {test_df.count()}")

    # --- pipeline tien xu ly + model ---
    gioi_tinh_idx = StringIndexer(inputCol="gender", outputCol="gender_idx", handleInvalid="keep")
    gioi_tinh_ohe = OneHotEncoder(inputCol="gender_idx", outputCol="gender_ohe")
    hut_thuoc_idx = StringIndexer(inputCol="smoking_history", outputCol="smoking_idx", handleInvalid="keep")
    hut_thuoc_ohe = OneHotEncoder(inputCol="smoking_idx", outputCol="smoking_ohe")

    assembler = VectorAssembler(
        inputCols=SO_CHI_SO + NHI_PHAN_CO_SAN + ["gender_ohe", "smoking_ohe"],
        outputCol="features_raw",
    )
    scaler = StandardScaler(inputCol="features_raw", outputCol="features")

    model = LogisticRegression(
        featuresCol="features",
        labelCol="diabetes",
        weightCol="sample_weight",
    )

    pipeline = Pipeline(stages=[
        gioi_tinh_idx, gioi_tinh_ohe,
        hut_thuoc_idx, hut_thuoc_ohe,
        assembler, scaler, model,
    ])

    pipeline_model = pipeline.fit(train_df)
    du_doan = pipeline_model.transform(test_df)

    # --- danh gia: Accuracy, Precision, Recall, F1 cho lop duong (diabetes=1) ---
    danh_gia = MulticlassClassificationEvaluator(labelCol="diabetes", predictionCol="prediction")

    accuracy = danh_gia.evaluate(du_doan, {danh_gia.metricName: "accuracy"})
    precision = danh_gia.evaluate(du_doan, {danh_gia.metricName: "precisionByLabel", danh_gia.metricLabel: 1.0})
    recall = danh_gia.evaluate(du_doan, {danh_gia.metricName: "recallByLabel", danh_gia.metricLabel: 1.0})
    f1 = danh_gia.evaluate(du_doan, {danh_gia.metricName: "fMeasureByLabel", danh_gia.metricLabel: 1.0})

    print("\n=== Kết quả đánh giá (PySpark) ===")
    print(f"Accuracy : {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall   : {recall:.4f}")
    print(f"F1       : {f1:.4f}")

    pipeline_model.write().overwrite().save(output_path)
    print(f"Đã lưu model vào {output_path}")

    spark.stop()


if __name__ == "__main__":
    main()

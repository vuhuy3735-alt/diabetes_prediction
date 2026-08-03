# Source code — Hệ thống dự đoán nguy cơ tiểu đường

Thiết kế theo Concept 1 (chương 4 môn BigData) cho Module 1, 2. Module 3
dùng Spark ML riêng, ngoài phạm vi Concept 1 (đã thống nhất lý do).

## Cài đặt

```bash
pip install -r requirements.txt
```

Cần thêm: MongoDB đang chạy (mặc định `mongodb://localhost:27017`, sửa
trong `config.py` nếu khác).

## Cấu trúc & tiến độ

```
SourceCode/
├── requirements.txt
├── README.md
├── config.py                          — cấu hình chung (Mongo URI, tên collection)
├── run_all.sh                         — chạy toàn bộ pipeline 1 lệnh (local, mô phỏng Hadoop)
├── module1_chuan_hoa_du_lieu/
│   ├── add_patient_id.py              [đã code, đã test]
│   ├── mapper_validate_clean.py       [đã code, đã test — 100000/100000 hợp lệ]
│   ├── reducer_validate_clean.py      [đã code, đã test]
│   ├── test_validate_clean_local.sh   [đã code, đã test]
│   ├── mapper_group_signature.py      [đã code, đã test — khóa = 8 chỉ số, không gồm nhãn]
│   └── reducer_group_signature.py     [đã code, đã test — 96055/100000 profile duy nhất]
├── module2_phan_tich_nguy_co/
│   ├── mapper_dist_stats.py           [đã code, đã test]
│   ├── reducer_dist_stats.py          [đã code, đã test]
│   ├── mapper_risk_rank.py            [đã code, đã test]
│   └── reducer_risk_rank.py           [đã code, đã test — output TSV, #1 HbA1c, #2 Bệnh tim...]
├── module3_du_doan/
│   ├── prototype_train_predict.py     [đã code, đã test — Accuracy 0.8865, F1 0.5809, lưu model.pkl]
│   └── train_predict_spark.py         [đã code, CHƯA test — cần máy có PySpark]
├── loader/
│   └── load_to_mongo.py               [đã code — logic parse đã test, CHƯA test với MongoDB thật]
└── streamlit_app/
    └── app.py                          [đã code — cú pháp đã kiểm tra, CHƯA chạy thật (thiếu streamlit)]
```

## Chạy nhanh — toàn bộ pipeline bằng 1 lệnh

```bash
bash run_all.sh diabetes_prediction_dataset.csv
```

Script này chạy lần lượt: `add_patient_id` → `validate_clean` →
`group_signature` → `dist_stats` → `risk_rank` → train model (lưu
`model.pkl`, tự copy vào `streamlit_app/`) → nạp toàn bộ vào MongoDB.

Sau khi chạy xong:

```bash
streamlit run streamlit_app/app.py
```

## Những phần CHƯA được Claude chạy thử thật (cần em tự xác nhận)

- `loader/load_to_mongo.py` — cần MongoDB thật đang chạy để test insert
- `streamlit_app/app.py` — cần `pip install streamlit pymongo` và MongoDB
  có dữ liệu để test giao diện
- `module3_du_doan/train_predict_spark.py` — cần máy có PySpark

Sandbox của Claude không có MongoDB/Streamlit/PySpark và không có
mạng để cài, nên 3 phần này chỉ được kiểm tra cú pháp (`py_compile`)
và kiểm tra logic parse dữ liệu tách riêng — chưa chạy end-to-end
thật. Mọi phần còn lại (Module 1, 2, 3-scikit-learn) đã chạy thật
trên toàn bộ 100.000 dòng dataset và cho đúng kết quả.

## Lưu ý quan trọng

- `dist_stats` đọc từ `clean.jsonl` (100.000 dòng, output của `validate_clean`) — **không** đọc từ
  `profiles.jsonl` (đã khử trùng) — để thống kê đúng dân số thực tế.
- `group_signature` khóa trùng lặp chỉ gồm 8 chỉ số sức khoẻ, **không** gồm nhãn `diabetes`.
- Chạy thật trên Hadoop Streaming: xem comment đầu mỗi file mapper/reducer (có sẵn lệnh
  `hadoop jar ... -mapper ... -reducer ...` mẫu).

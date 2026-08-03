# Module 3 · Dự đoán

Chưa code. Dùng Spark ML (Logistic Regression nhị phân), nằm ngoài
phạm vi Concept 1 vì huấn luyện model cần xử lý toàn bộ dữ liệu cùng
lúc, không hợp với cách MapReduce xử lý từng key độc lập.

Input: profile duy nhất từ job `group_signature` (Module 1) — đã gom
các hồ sơ trùng 8 chỉ số, tránh rò rỉ dữ liệu khi chia train/test.

Output: model + 4 chỉ số đánh giá (Accuracy, Precision, Recall, F1).

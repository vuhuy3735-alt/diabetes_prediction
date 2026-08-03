#!/usr/bin/env bash
# Chay toan bo pipeline tu dau den cuoi (mo phong local, khong can Hadoop that).
#
# Cach dung (chay tu thu muc goc SourceCode/):
#   bash run_all.sh duong_dan_toi_dataset_goc.csv
#
# Yeu cau da cai: pip install -r requirements.txt
# Yeu cau da co MongoDB dang chay (mongod) de buoc nap du lieu chay duoc.
set -e

# Tu nhan dien lenh Python: may co python3 (Mac/Linux) hay chi co python (Windows)
if command -v python3 >/dev/null 2>&1; then
    PY=python3
elif command -v python >/dev/null 2>&1; then
    PY=python
else
    echo "Khong tim thay python hoac python3 trong PATH" >&2
    exit 1
fi

DATASET=${1:?"Cach dung: bash run_all.sh diabetes_prediction_dataset.csv"}

echo "=== Module 1: VALIDATE_CLEAN + GROUP_SIGNATURE ==="
cd module1_chuan_hoa_du_lieu
$PY add_patient_id.py "../$DATASET" patients_with_id.csv
cat patients_with_id.csv | $PY mapper_validate_clean.py | sort | $PY reducer_validate_clean.py > clean.jsonl
cat clean.jsonl | $PY mapper_group_signature.py | sort | $PY reducer_group_signature.py > profiles.jsonl
cd ..

echo "=== Module 2: DIST_STATS + RISK_RANK ==="
cd module2_phan_tich_nguy_co
cat ../module1_chuan_hoa_du_lieu/clean.jsonl | $PY mapper_dist_stats.py | sort | $PY reducer_dist_stats.py > dist_stats.tsv
cat dist_stats.tsv | $PY mapper_risk_rank.py | $PY reducer_risk_rank.py > risk_rank.tsv
cd ..

echo "=== Module 3: TRAIN_PREDICT (scikit-learn) ==="
cd module3_du_doan
cp ../module1_chuan_hoa_du_lieu/profiles.jsonl .
$PY prototype_train_predict.py profiles.jsonl model.pkl
cp model.pkl ../streamlit_app/model.pkl
cd ..

echo "=== Nap du lieu vao MongoDB ==="
$PY loader/load_to_mongo.py \
    --patients module1_chuan_hoa_du_lieu/clean.jsonl \
    --dist-stats module2_phan_tich_nguy_co/dist_stats.tsv \
    --risk-rank module2_phan_tich_nguy_co/risk_rank.tsv

echo ""
echo "=== XONG. Chay giao dien bang lenh: ==="
echo "streamlit run streamlit_app/app.py"

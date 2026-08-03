#!/usr/bin/env python3
"""Nạp dữ liệu đã xử lý (output các job Module 1, 2) vào MongoDB.

Đây là bước RIÊNG, chạy SAU khi các job MapReduce đã chạy xong — đúng
nguyên tắc MongoDB chỉ nhận dữ liệu đã publish, không phải nguồn xử lý
chính (đã bàn ở phần thiết kế Concept 1).

Cách dùng (chạy từ thư mục gốc SourceCode/):
    python loader/load_to_mongo.py \
        --patients module1_chuan_hoa_du_lieu/clean.jsonl \
        --dist-stats module2_phan_tich_nguy_co/dist_stats.tsv \
        --risk-rank module2_phan_tich_nguy_co/risk_rank.tsv

Yêu cầu: đã cài pymongo (pip install pymongo) và có MongoDB đang chạy
(mặc định mongodb://localhost:27017 — sửa trong config.py nếu khác).
"""
import sys
import os
import json
import argparse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import MONGO_URI, DB_NAME, COLL_PATIENTS, COLL_DIST_STATS, COLL_RISK_RANK

from pymongo import MongoClient


NUMERIC_FIELDS = ["age", "bmi", "HbA1c_level", "blood_glucose_level"]
INT_FIELDS = ["hypertension", "heart_disease", "diabetes"]


def doc_patients(path):
    """Doc clean.jsonl (output validate_clean), ep kieu so cho de loc/tim kiem."""
    docs = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            row.pop("errors", None)  # khong can giu danh sach loi (da valid=True het)
            for c in NUMERIC_FIELDS:
                if c in row:
                    row[c] = float(row[c])
            for c in INT_FIELDS:
                if c in row:
                    row[c] = int(float(row[c]))
            docs.append(row)
    return docs


def doc_dist_stats(path):
    """Doc dist_stats.tsv, dinh dang: 'chi_so=nhom<TAB>n=..<TAB>mac=..<TAB>ty_le_mac=X%'."""
    docs = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or "\t" not in line:
                continue
            parts = line.split("\t")
            chi_so, nhom = parts[0].split("=", 1)
            n = int(parts[1].replace("n=", ""))
            mac = int(parts[2].replace("mac=", ""))
            ty_le = float(parts[3].replace("ty_le_mac=", "").replace("%", ""))
            docs.append({
                "chi_so": chi_so, "nhom": nhom,
                "so_nguoi": n, "so_mac": mac, "ty_le_mac": ty_le,
            })
    return docs


def doc_risk_rank(path):
    """Doc risk_rank.tsv (co header): hang, chi_so, bien_do, thap_nhat, cao_nhat."""
    docs = []
    with open(path, encoding="utf-8") as f:
        header = None
        for line in f:
            line = line.strip()
            if not line:
                continue
            fields = line.split("\t")
            if header is None:
                header = fields
                continue
            row = dict(zip(header, fields))
            docs.append({
                "hang": int(row["hang"]),
                "chi_so": row["chi_so"],
                "bien_do": float(row["bien_do"]),
                "thap_nhat": float(row["thap_nhat"]),
                "cao_nhat": float(row["cao_nhat"]),
            })
    return docs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--patients", required=True)
    parser.add_argument("--dist-stats", required=True)
    parser.add_argument("--risk-rank", required=True)
    args = parser.parse_args()

    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]

    patients = doc_patients(args.patients)
    db[COLL_PATIENTS].drop()
    if patients:
        db[COLL_PATIENTS].insert_many(patients)
    print(f"Đã nạp {len(patients)} bệnh nhân vào {DB_NAME}.{COLL_PATIENTS}")

    dist_stats = doc_dist_stats(args.dist_stats)
    db[COLL_DIST_STATS].drop()
    if dist_stats:
        db[COLL_DIST_STATS].insert_many(dist_stats)
    print(f"Đã nạp {len(dist_stats)} dòng thống kê vào {DB_NAME}.{COLL_DIST_STATS}")

    risk_rank = doc_risk_rank(args.risk_rank)
    db[COLL_RISK_RANK].drop()
    if risk_rank:
        db[COLL_RISK_RANK].insert_many(risk_rank)
    print(f"Đã nạp {len(risk_rank)} dòng xếp hạng vào {DB_NAME}.{COLL_RISK_RANK}")

    client.close()


if __name__ == "__main__":
    main()

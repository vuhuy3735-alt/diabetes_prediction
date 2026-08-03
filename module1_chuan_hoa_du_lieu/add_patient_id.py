#!/usr/bin/env python3
"""Them cot patient_id (P1, P2, ...) vao dau file CSV goc.

Dataset diabetes_prediction_dataset.csv khong co san ID benh nhan,
nen buoc nay chay 1 lan (ngoai Hadoop) truoc khi day du lieu len
MongoDB (raw) va HDFS (raw), de cac job VALIDATE_CLEAN, GROUP_SIGNATURE,
DIST_STATS, RISK_RANK deu dung chung mot patient_id lam key.

Cach dung:
    python3 add_patient_id.py diabetes_prediction_dataset.csv patients_with_id.csv
"""
import csv
import sys


def main():
    if len(sys.argv) != 3:
        print("Usage: python add_patient_id.py input.csv output.csv")
        sys.exit(1)

    src, dst = sys.argv[1], sys.argv[2]
    with open(src, newline="", encoding="utf-8") as f_in, \
            open(dst, "w", newline="", encoding="utf-8") as f_out:
        reader = csv.reader(f_in)
        writer = csv.writer(f_out)

        header = next(reader)
        writer.writerow(["patient_id"] + header)

        count = 0
        for i, row in enumerate(reader, start=1):
            writer.writerow([f"P{i}"] + row)
            count += 1

    print(f"Da ghi {dst} voi cot patient_id ({count} dong)")


if __name__ == "__main__":
    main()

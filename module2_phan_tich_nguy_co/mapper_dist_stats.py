#!/usr/bin/env python3
"""Mapper - Job DIST_STATS (Module 2): thong ke ty le mac benh theo tung
nhom cua 8 chi so suc khoe.

Input (stdin): output cua job GROUP_SIGNATURE (Module 1) - 1 dong JSON/
    benh nhan DUY NHAT (da khu trung lap).

Output (stdout): key<TAB>value
    - key = "chi_so=nhom" (vd "Tuoi=40-49")
    - value = "dem,nhan" (dem luon la 1, nhan la 0/1 co mac benh)

Logic nhom giong het job1.py/mapper.py ban truoc (da xac nhan dung qua
Hadoop Streaming that, ra dung so lieu tham chieu).
"""
import sys
import json

NGUONG_TUOI = [40, 50, 60]
NGUONG_HBA1C = [5.7, 6.5]
NGUONG_GLUCOSE = [100, 126]
NGUONG_BMI = [18.5, 25, 30]

BUCKETS = {
    "Tuoi":    ["<40", "40-49", "50-59", ">=60"],
    "HbA1c":   ["<5.7", "5.7-6.4", ">=6.5"],
    "Glucose": ["<100", "100-125", ">=126"],
    "BMI":     ["<18.5", "18.5-24.9", "25-29.9", ">=30"],
}


def nhom(gia_tri, nguong, nhan):
    for t, n in zip(nguong, nhan):
        if gia_tri < t:
            return n
    return nhan[-1]


def main():
    for raw_line in sys.stdin:
        line = raw_line.rstrip("\r\n")
        if not line:
            continue
        row = json.loads(line)

        try:
            age = float(row["age"])
            hba1c = float(row["HbA1c_level"])
            glucose = float(row["blood_glucose_level"])
            bmi = float(row["bmi"])
            hypertension = int(float(row["hypertension"]))
            heart_disease = int(float(row["heart_disease"]))
            y = int(float(row["diabetes"]))
            gender = row["gender"]
            smoking = row["smoking_history"]
        except (KeyError, ValueError):
            continue

        print(f"Tuoi={nhom(age, NGUONG_TUOI, BUCKETS['Tuoi'])}\t1,{y}")
        print(f"HbA1c={nhom(hba1c, NGUONG_HBA1C, BUCKETS['HbA1c'])}\t1,{y}")
        print(f"Glucose={nhom(glucose, NGUONG_GLUCOSE, BUCKETS['Glucose'])}\t1,{y}")
        print(f"BMI={nhom(bmi, NGUONG_BMI, BUCKETS['BMI'])}\t1,{y}")
        print(f"CaoHuyetAp={'co' if hypertension else 'khong'}\t1,{y}")
        print(f"BenhTim={'co' if heart_disease else 'khong'}\t1,{y}")
        print(f"GioiTinh={gender}\t1,{y}")
        print(f"HutThuoc={smoking}\t1,{y}")


if __name__ == "__main__":
    main()

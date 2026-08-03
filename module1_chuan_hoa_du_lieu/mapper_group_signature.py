#!/usr/bin/env python3
"""Mapper - Job GROUP_SIGNATURE: gom cac ho so trung nhau CHI THEO 8 CHI SO
SUC KHOE (khong gom nhan diabetes) de khu trung lap, tranh ro ri du lieu
khi chia train/test o Module 3 (2 ban ghi giong het 8 chi so khong duoc
phep 1 ban vao train, 1 ban vao test - du nhan co the khac nhau).

Input (stdin): 1 dong JSON cho moi benh nhan HOP LE, la output cua job
    VALIDATE_CLEAN (Module 1, job 1).

Output (stdout): key<TAB>value(JSON)
    - key = "chu ky" ghep tu DUNG 8 chi so suc khoe (khong gom nhan)
    - value = ban ghi JSON goc (giu nguyen patient_id de truy vet)
"""
import sys
import json

CAC_TRUONG_CHU_KY = [
    "gender", "age", "hypertension", "heart_disease", "smoking_history",
    "bmi", "HbA1c_level", "blood_glucose_level",
]


def tao_chu_ky(row):
    return "|".join(str(row.get(c, "")) for c in CAC_TRUONG_CHU_KY)


def main():
    for raw_line in sys.stdin:
        line = raw_line.rstrip("\r\n")
        if not line:
            continue
        row = json.loads(line)
        khoa = tao_chu_ky(row)
        print(f"{khoa}\t{json.dumps(row, ensure_ascii=False)}")


if __name__ == "__main__":
    main()

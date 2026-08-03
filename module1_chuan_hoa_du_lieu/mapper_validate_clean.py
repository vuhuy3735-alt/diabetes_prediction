#!/usr/bin/env python3
"""Mapper - Job VALIDATE_CLEAN: lam sach va kiem dinh du lieu benh nhan.

Input (stdin): moi dong la 1 ban ghi CSV, dong dau la header, cot dau
    la patient_id:
    patient_id,gender,age,hypertension,heart_disease,smoking_history,
    bmi,HbA1c_level,blood_glucose_level,diabetes

Output (stdout): key<TAB>value(JSON)
    - key  = patient_id da zero-padding, de Hadoop sort dung thu tu
             P1, P2, ... P100000 (thay vi P1, P10, P100...)
    - value = JSON cua ban ghi, kem "valid": true/false va "errors": [...]
"""
import sys
import json

VALID_GENDER = {"Male", "Female", "Other"}
VALID_SMOKING = {"never", "No Info", "current", "former", "not current", "ever"}


def validate(row):
    errors = []

    if row.get("gender") not in VALID_GENDER:
        errors.append("gender_invalid")

    try:
        age = float(row.get("age", ""))
        if age <= 0 or age > 120:
            errors.append("age_out_of_range")
    except (TypeError, ValueError):
        errors.append("age_not_number")

    for flag in ("hypertension", "heart_disease", "diabetes"):
        if row.get(flag) not in ("0", "1"):
            errors.append(f"{flag}_invalid")

    if row.get("smoking_history") not in VALID_SMOKING:
        errors.append("smoking_history_invalid")

    try:
        bmi = float(row.get("bmi", ""))
        if bmi <= 0 or bmi > 100:
            errors.append("bmi_out_of_range")
    except (TypeError, ValueError):
        errors.append("bmi_not_number")

    try:
        hba1c = float(row.get("HbA1c_level", ""))
        if hba1c <= 0 or hba1c > 20:
            errors.append("hba1c_out_of_range")
    except (TypeError, ValueError):
        errors.append("hba1c_not_number")

    try:
        glucose = float(row.get("blood_glucose_level", ""))
        if glucose <= 0 or glucose > 500:
            errors.append("glucose_out_of_range")
    except (TypeError, ValueError):
        errors.append("glucose_not_number")

    return errors


def make_sort_key(patient_id):
    digits = "".join(ch for ch in patient_id if ch.isdigit())
    prefix = "".join(ch for ch in patient_id if not ch.isdigit())
    if digits:
        return f"{prefix}{digits.zfill(8)}"
    return patient_id


def main():
    header = None
    for raw_line in sys.stdin:
        line = raw_line.rstrip("\r\n")
        if not line:
            continue

        fields = line.split(",")

        if header is None:
            header = fields
            continue

        if len(fields) != len(header):
            continue

        row = dict(zip(header, fields))
        patient_id = row.get("patient_id")
        if not patient_id:
            continue

        errors = validate(row)
        row["valid"] = len(errors) == 0
        row["errors"] = errors

        key = make_sort_key(patient_id)
        print(f"{key}\t{json.dumps(row, ensure_ascii=False)}")


if __name__ == "__main__":
    main()

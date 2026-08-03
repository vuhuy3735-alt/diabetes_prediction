#!/usr/bin/env python3
"""Reducer - Job VALIDATE_CLEAN: gop va ghi ra ho so sach cho tung benh nhan.

Input (stdin, Hadoop da sort theo key): key<TAB>value(JSON)
Output (stdout): 1 dong JSON cho moi patient_id hop le (bo qua ban ghi loi)
Output (stderr): thong ke tong so dong / hop le / loi - dung lam bao cao
    chat luong du lieu, khong can chay them job rieng cho viec nay.
"""
import sys
import json


def main():
    current_key = None
    kept_record = None
    total = 0
    valid = 0
    invalid = 0

    for raw_line in sys.stdin:
        line = raw_line.rstrip("\r\n")
        if not line or "\t" not in line:
            continue

        key, value = line.split("\t", 1)
        record = json.loads(value)
        total += 1

        if key != current_key:
            if current_key is not None and kept_record is not None:
                print(json.dumps(kept_record, ensure_ascii=False))
            current_key = key
            kept_record = None

        if record.get("valid"):
            kept_record = record
            valid += 1
        else:
            invalid += 1

    if current_key is not None and kept_record is not None:
        print(json.dumps(kept_record, ensure_ascii=False))

    sys.stderr.write(
        f"VALIDATE_CLEAN summary: total={total} valid={valid} invalid={invalid}\n"
    )


if __name__ == "__main__":
    main()

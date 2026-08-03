#!/usr/bin/env python3
"""Reducer - Job GROUP_SIGNATURE: voi moi chu ky (Hadoop da sort/gom san),
GIU LAI 1 BAN GHI DAI DIEN nhung GAN THEM duplicate_count va patient_ids
cua tat ca benh nhan trung nhau - de Module 3 dung lam trong so mau khi
train (sample_weight = duplicate_count).

Day la REDUCE THAT (khac voi job VALIDATE_CLEAN): 1 khoa co the nhan
NHIEU gia tri (nhieu benh nhan trung het 8 chi so) va reducer THAT SU
gop chung lai thanh 1, khong chi loc don le.

Input (stdin, da sort theo key): key<TAB>value(JSON)
Output (stdout): 1 dong JSON cho moi chu ky duy nhat, co them 2 truong:
    - duplicate_count: so benh nhan trung nhau o chu ky nay
    - patient_ids: danh sach patient_id trung nhau (de truy vet)
Output (stderr): thong ke tong so dong vao / so ho so duy nhat con lai
"""
import sys
import json


def main():
    current_key = None
    dai_dien = None
    danh_sach_id = []
    total = 0
    unique = 0

    def ghi_ra(record, ids):
        record["duplicate_count"] = len(ids)
        record["patient_ids"] = ids
        print(json.dumps(record, ensure_ascii=False))

    for raw_line in sys.stdin:
        line = raw_line.rstrip("\r\n")
        if not line or "\t" not in line:
            continue
        key, value = line.split("\t", 1)
        total += 1
        record = json.loads(value)

        if key != current_key:
            if current_key is not None:
                ghi_ra(dai_dien, danh_sach_id)
                unique += 1
            current_key = key
            dai_dien = record  # chi giu ban ghi DAU TIEN gap cua chu ky nay lam dai dien
            danh_sach_id = []

        danh_sach_id.append(record.get("patient_id"))

    if current_key is not None:
        ghi_ra(dai_dien, danh_sach_id)
        unique += 1

    sys.stderr.write(f"GROUP_SIGNATURE summary: total={total} unique={unique} "
                      f"trung_lap={total - unique}\n")


if __name__ == "__main__":
    main()

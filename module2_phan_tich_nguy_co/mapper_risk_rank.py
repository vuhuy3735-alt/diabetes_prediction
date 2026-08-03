#!/usr/bin/env python3
"""Mapper - Job RISK_RANK (Module 2): doc output cua job DIST_STATS,
chuyen tiep tung dong ve MOT reducer duy nhat.

Vi sao dung 1 khoa co dinh (giong Module B cua nhom tham khao)?
Muc tieu la XEP HANG chi so nao tach biet ro nhat giua nhom mac/khong
mac benh - can nhin THAY TOAN BO 27 dong ket qua CUNG LUC de so sanh
CHEO giua cac chi so, khong the tinh rieng le tung dong nhu DIST_STATS.
Day la vi du chinh dang cua viec dung 1 khoa: khong phai "cho giong
so do", ma vi ban chat bai toan yeu cau nhin toan cuc.

Input (stdin): output cua job DIST_STATS
    "chi_so=nhom<TAB>n=...<TAB>mac=...<TAB>ty_le_mac=X%"

Output (stdout): "ALL<TAB>chi_so,nhom,ty_le_mac"
"""
import sys


def main():
    for raw_line in sys.stdin:
        line = raw_line.rstrip("\r\n")
        if not line or "\t" not in line:
            continue
        parts = line.split("\t")
        khoa_nhom = parts[0]  # vd "Tuoi=40-49"
        ty_le_str = parts[-1]  # vd "ty_le_mac=6.84%"

        if "=" not in khoa_nhom or "ty_le_mac=" not in ty_le_str:
            continue

        chi_so, nhom = khoa_nhom.split("=", 1)
        ty_le = float(ty_le_str.replace("ty_le_mac=", "").replace("%", ""))

        print(f"ALL\t{chi_so},{nhom},{ty_le}")


if __name__ == "__main__":
    main()

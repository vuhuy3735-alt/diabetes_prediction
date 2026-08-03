#!/usr/bin/env python3
"""Reducer - Job RISK_RANK (Module 2): nhan TOAN BO du lieu (chi 1 khoa
"ALL"), tinh BIEN DO chenh lech ty le mac benh (max - min giua cac nhom)
cho tung chi so, roi XEP HANG giam dan - chi so nao co bien do lon nhat
la chi so "tach biet" ro nhat giua nguoi mac va khong mac benh.

Input (stdin): "ALL<TAB>chi_so,nhom,ty_le_mac"
Output (stdout): TSV co cau truc, 1 dong header + N dong xep hang, de
    nap thang vao MongoDB (xem loader/load_to_mongo.py):
    hang<TAB>chi_so<TAB>bien_do<TAB>thap_nhat<TAB>cao_nhat
"""
import sys
from collections import defaultdict


def main():
    theo_chi_so = defaultdict(list)  # chi_so -> [ty_le1, ty_le2, ...]

    for raw_line in sys.stdin:
        line = raw_line.rstrip("\r\n")
        if not line or "\t" not in line:
            continue
        _, value = line.split("\t", 1)
        chi_so, nhom, ty_le_str = value.split(",")
        theo_chi_so[chi_so].append(float(ty_le_str))

    ket_qua = []
    for chi_so, danh_sach in theo_chi_so.items():
        bien_do = max(danh_sach) - min(danh_sach)
        ket_qua.append((chi_so, bien_do, min(danh_sach), max(danh_sach)))

    ket_qua.sort(key=lambda t: -t[1])

    print("hang\tchi_so\tbien_do\tthap_nhat\tcao_nhat")
    for hang, (chi_so, bien_do, mn, mx) in enumerate(ket_qua, 1):
        print(f"{hang}\t{chi_so}\t{bien_do:.2f}\t{mn:.2f}\t{mx:.2f}")


if __name__ == "__main__":
    main()

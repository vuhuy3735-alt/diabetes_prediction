#!/usr/bin/env python3
"""Reducer - Job DIST_STATS (Module 2): voi moi khoa (chi_so=nhom), cong
dem va cong so mac benh -> tinh ty le mac benh (%).

Giong het reducer.py da chay qua Hadoop Streaming that o tuan truoc,
chi doi ten cho khop cau truc SourceCode moi.
"""
import sys


def in_ket_qua(khoa, n, mac):
    ty_le = 100.0 * mac / n if n else 0.0
    print(f"{khoa}\tn={n}\tmac={mac}\tty_le_mac={ty_le:.2f}%")


def main():
    khoa_hien_tai = None
    n_tong = 0
    mac_tong = 0

    for raw_line in sys.stdin:
        line = raw_line.rstrip("\r\n")
        if not line or "\t" not in line:
            continue
        khoa, gia_tri = line.split("\t", 1)
        dem_str, nhan_str = gia_tri.split(",")
        dem, nhan = int(dem_str), int(nhan_str)

        if khoa != khoa_hien_tai:
            if khoa_hien_tai is not None:
                in_ket_qua(khoa_hien_tai, n_tong, mac_tong)
            khoa_hien_tai = khoa
            n_tong = 0
            mac_tong = 0

        n_tong += dem
        mac_tong += nhan

    if khoa_hien_tai is not None:
        in_ket_qua(khoa_hien_tai, n_tong, mac_tong)


if __name__ == "__main__":
    main()

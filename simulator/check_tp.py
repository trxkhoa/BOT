"""Mọi lệnh thật phải có SL và TP đúng phía, TP không gần hơn 1R.
Dùng: python3 check_tp.py out/*.csv"""
import sys

n = bad = hit = 0
for path in sys.argv[1:]:
    if "sample" in path or "notp" in path:
        continue
    for line in open(path, encoding="utf-8-sig"):
        f = line.rstrip("\r\n").split(";")
        if f[0] == "PHANTICH" and f[5] == "VAOLENH":
            n += 1
            d = 1 if f[1].endswith("-M") else -1
            entry, sl, tp = float(f[20]), float(f[21]), float(f[22])
            risk = d * (entry - sl)
            bad += not (tp > 0 and risk > 0 and d * (tp - entry) >= 0.98 * risk)
        elif f[0] == "KETQUA" and f[4] == "THAT":
            hit += f[9] == "TP"
print(f"{n} lệnh thật, {bad} lệnh thiếu hoặc sai TP, {hit} lệnh chạm TP")
sys.exit(1 if bad or n == 0 or hit == 0 else 0)

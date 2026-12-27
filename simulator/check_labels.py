"""Mọi lệnh thật và ảo phải có nhãn SMC hoặc ICT, và comment lệnh không dài quá 31 ký tự (giới hạn của MT5).
Dùng: python3 check_labels.py out/*.csv"""
import re
import sys

bad = n = 0
for path in sys.argv[1:]:
    if "sample" in path:
        continue
    for line in open(path, encoding="utf-8-sig"):
        f = line.rstrip("\n").rstrip("\r").split(";")
        if f[0] == "KETQUA":
            n += 1
            bad += f[-1] not in ("SMC", "ICT")
        elif f[0] == "PHANTICH" and f[5] == "VAOLENH":
            n += 1
            bad += f[28] not in ("SMC", "ICT") or not (0 <= int(f[29]) < 32 and 0 <= int(f[30]) < 32)

src = open("../mql5/TTFM_MemoryBot.mq5", encoding="utf-8").read()
names = ["TTFM C2"]
for fn in ("PairName", "SmcName"):
    body = src[src.index("string " + fn + "("):]
    body = body[:min(k for k in (body.find("}\n"), body.find("\n  }")) if k > 0)]
    names += re.findall(r'"([^"]+)"', body)
longest = max(len(f"SMC | {x} | S5 I5") for x in names)
print(f"{n} dòng, {bad} dòng thiếu nhãn, comment dài nhất {longest} ký tự ({len(names)} mô hình)")
sys.exit(1 if bad or longest > 31 or n == 0 or len(names) < 8 else 0)

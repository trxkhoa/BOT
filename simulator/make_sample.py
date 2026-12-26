"""Tạo nến ngẫu nhiên để thử mã EA. Không dùng để đánh giá lợi thế.
Dùng: python3 make_sample.py out/sample.csv [giá đầu] [số năm] [seed] [khung phút, mặc định 3]"""
import sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import numpy as np

path = sys.argv[1]
price = float(sys.argv[2]) if len(sys.argv) > 2 else 2000.0
years = float(sys.argv[3]) if len(sys.argv) > 3 else 2
rng = np.random.default_rng(int(sys.argv[4]) if len(sys.argv) > 4 else 1)
TF = int(sys.argv[5]) if len(sys.argv) > 5 else 3
NY, UTC = ZoneInfo("America/New_York"), ZoneInfo("UTC")

with open(path, "w") as f:
    day = datetime(2023, 1, 1)
    end = day + timedelta(days=int(365 * years))
    while day < end:
        if day.weekday() in (6, 0, 1, 2, 3):              # phiên mở 18:00 Chủ nhật đến thứ Năm
            t0 = day.replace(hour=18, tzinfo=NY).astimezone(UTC).timestamp()
            for k in range(1380 // TF):                   # 23 giờ
                hour = (18 + k * TF / 60) % 24
                vol = 0.0006 if 8 <= hour < 16 else 0.0003
                p = price * np.exp(np.cumsum(rng.normal(0, vol * (TF / 3) ** 0.5 / 60 ** 0.5, 60)))
                o, price = price, float(p[-1])
                f.write(f"{int(t0) + k * TF * 60},{o:.2f},{max(o, p.max()):.2f},{min(o, p.min()):.2f},{price:.2f},{int(rng.gamma(4, 250 * vol / 0.0003))}\n")
        day += timedelta(days=1)

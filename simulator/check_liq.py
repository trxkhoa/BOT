# Kiểm tra độc lập bản đồ thanh khoản: python3 check_liq.py <nến.csv> <dữ liệu.csv> [...]
# Mỗi TP ghi là "thanh khoản ..." phải đúng bằng đỉnh (đáy) của một nến có trước lúc vào lệnh,
# và từ nến đó tới lúc vào chưa có nến nào vượt qua mức này.
import sys, numpy as np, calendar, time
def ts(x): return calendar.timegm(time.strptime(x, '%Y.%m.%d %H:%M'))
bad = n = out = 0
for bars, f in zip(sys.argv[1::2], sys.argv[2::2]):
    a = np.loadtxt(bars, delimiter=',', usecols=(0, 2, 3)); t, h, l = a[:, 0], a[:, 1], a[:, 2]
    step = np.median(np.diff(t[:5000]))
    for line in open(f, encoding='utf-8-sig'):
        p = line.rstrip('\r\n').split(';')
        if p[0] != 'PHANTICH' or len(p) < 32 or p[5] not in ('VAOLENH', 'BOQUA'): continue
        if not p[31].startswith('thanh khoản'): out += 1; continue
        en, sl, tp = map(float, p[20:23]); d = 1 if en > sl else -1
        k = len(p[22].split('.')[1]) if '.' in p[22] else 0; eps = 0.51 * 10 ** -k
        i = np.searchsorted(t, ts(p[3]) - step + 1)            # chỉ xét nến đã đóng trước lúc vào
        w = (h if d > 0 else -l)[max(0, i - int(100 * 86400 / step)):i]
        hit = np.flatnonzero(np.abs(w - d * tp) <= eps); n += 1
        # chưa bị quét: sau lần cuối giá chạm đúng mức này, không có nến nào vượt qua
        ok = len(hit) > 0 and w[hit[-1]:].max() <= d * tp + eps and d * (tp - en) >= 2.6 * abs(en - sl)   # chọn từ 3R, khớp lệnh có thể trượt giá
        if not ok:
            bad += 1
            if bad <= 5: print('SAI', p[1], p[31], tp, len(hit), w[hit[-1]:].max() if len(hit) else None)
print(f'{n} lệnh có TP ở vùng thanh khoản, {out} lệnh dùng mốc của phương pháp, {bad} lệnh sai')
sys.exit(1 if bad or n == 0 else 0)

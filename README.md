# TTFM MemoryBot

EA cho MetaTrader 5, tự động hoàn toàn. Bot ghi mỗi phân tích thành văn bản, kể cả lệnh bị bỏ qua, rồi tự chấm lại khi có kết quả.

**Trạng thái:** v5.40, đang chờ biên dịch và backtest trong MT5. Bản 4.10 đã chạy trong Strategy Tester (tick thật, 2026): 4 biểu đồ, 455 lệnh, +68,8R. Chưa dùng với tiền thật.

## Mô hình theo mã

| Mã | Mô hình | Ghi chú |
|---|---|---|
| XAUUSD | Phá vùng Á, lọc theo nến D1 | Mặc định |
| USDJPY | Phá vùng Á | Mặc định |
| USDJPY | Giờ chốt tỷ giá Tokyo (M1) | Biểu đồ thứ hai, `InpPair = PAIR_FIX` |
| EURJPY, GBPJPY | Giờ chốt tỷ giá Tokyo, chỉ bán | Mặc định, tùy chọn |
| NAS100 / USTEC | Vùng nhiễu, lọc khoảng trống mở cửa | Mặc định |
| NAS100 / USTEC | Phá vùng trước giờ mở cửa (M1) | Biểu đồ thứ hai, `InpPair = PAIR_PREOPEN` |
| NAS100 / USTEC | ICT 10h | Biểu đồ thứ ba, `InpPair = PAIR_ICT_10H` |
| NAS100 / USTEC | CRT + ABS | Tùy chọn, `InpPair = PAIR_CRT_ABS`, chỉ chạy ảo |
| SP500 / US500 | ICT 10h | Mặc định |
| XAUUSD, NAS100, US500 | SMC (M1) | Biểu đồ thêm, `InpPair = PAIR_SMC`. US500 chỉ mua |
| EURUSD | SMC (M1) | Mặc định, chỉ chạy ảo vì chưa có lợi thế sau phí |

Mã khác chỉ được phân tích và theo dõi ảo. Trong Strategy Tester có thể đặt `InpTestedOnly = false` để thử cặp khác.

## Cách thoát lệnh

Input đầu tiên, `InpExit`, chọn một trong ba cách. Khối lượng luôn tính theo Kelly.

| `InpExit` | TP | Sau khi vào lệnh | R mỗi năm | Tỷ lệ thắng | Sụt lớn nhất | Kelly 10.000 USD: lãi giữa |
|---|---|---|---|---|---|---|
| 0. Theo phương pháp (v5.30) | Mốc của phương pháp | Dời SL, vùng nhiễu thoát sớm | 164 | 44% | 62R | +40% |
| **1. Đặt rồi để yên (mặc định)** | **Vùng thanh khoản** | **Không đụng tới** | **154** | **41%** | **64R** | **+29%** |
| 2. Thanh khoản, có dời SL | Vùng thanh khoản | Dời SL như v5.30 | 155 | 44% | 52R | +36% |

Vùng thanh khoản là đỉnh/đáy ngày, đỉnh/đáy tuần hoặc swing H1 chưa bị quét, cách entry từ 3R. Bot ưu tiên vùng xa nhất còn trong tầm một biên độ ngày; không có thì lấy vùng gần nhất ngoài tầm đó. Phía trước trống (17% số lệnh) thì dùng mốc của phương pháp.

- Khoảng 5,5% số lệnh chạm TP. 47% thoát ở SL, phần còn lại đóng khi hết phiên.
- TP ở thanh khoản tốt hơn TP cùng khoảng cách đặt ở chỗ khác, nhưng chênh ít (t-stat gộp 12,2 so với 11,9).
- Mọi chế độ vẫn đóng lệnh lúc hết phiên và khi chạm giới hạn lỗ của quỹ.

## SL và TP theo phương pháp

Mọi lệnh gửi lên sàn đều có SL và TP. SL giống nhau ở cả ba chế độ. Với `InpExit = 0`, TP lấy từ mốc của chính phương pháp (nhóm input 2B): độ rộng vùng Á, biên độ ngày trung bình, giữa hoặc phía đối diện của ngày trước. Bảng đầy đủ ở [CHANGELOG](CHANGELOG.md).

Mốc tốt nhất khi đo nằm xa, nên chỉ khoảng 5% số lệnh chạm TP. Phần còn lại thoát ở SL, ở entry hoặc cuối phiên.

| Cách đặt TP, 10 biểu đồ | Chạm TP | Tỷ lệ thắng | R mỗi năm |
|---|---|---|---|
| Gần (1 lần vùng, 1R...) | 37% | 49% | 83 |
| Vừa (3 lần vùng, 1,5R...) | 13% | 45% | 134 |
| **Mốc của v5.30** | **5%** | **44%** | **164** |

## Nhãn SMC / ICT

Mỗi lệnh có comment dạng `SMC | SMC2 PHACAUTRUC | S4 I2`: nhãn, mô hình, số điều kiện SMC và ICT đủ trên 5. Nhãn cũng hiện trên biểu đồ, trong nhật ký và CSV.

- Lệnh từ ba thiết lập SMC mang nhãn SMC. Lệnh ICT 10h, C2/C3, CRT+ABS mang nhãn ICT.
- Mô hình khác lấy bên có nhiều điều kiện hơn, bằng nhau thì ICT.
- Nhãn không dự báo thắng thua: trên 5 mô hình, hai nhãn lệch nhau không quá 0,04R.

## Kết quả mô phỏng 2010-2026

R là số tiền rủi ro của một lệnh. Đã trừ spread và trượt giá giả định, chưa trừ commission.

| Bộ biểu đồ | Lệnh mỗi tuần | Ngày có lệnh | R mỗi năm | Sụt lớn nhất |
|---|---|---|---|---|
| v2.00: ICT 10h | 0,7 | 12% | 7 | 27R |
| v3.00: 4 biểu đồ | 8,5 | 99,5% | 45 | 30R |
| v4.00: 5 biểu đồ | 12,1 | 99,5% | 70 | 32R |
| v4.10: 5 biểu đồ | 11,2 | 99,4% | 71 | 26R |
| v5.00: 6 biểu đồ | 15,2 | 99,9% | 97 | 47R |
| v5.00: 5 biểu đồ, không vàng (vốn nhỏ) | 11,6 | 99,9% | 65 | 49R |
| v5.10: 7 biểu đồ, thêm USDJPY giờ chốt | 17,3 | 99,9% | 115 | 44R |
| v5.10: 9 biểu đồ, thêm cả EURJPY và GBPJPY | 19,6 | 99,9% | 128 | 44R |
| v5.20: 9 biểu đồ, thêm SMC trên NAS100 và US500 | 18,3 | 100% | 139 | 52R |
| v5.20: 10 biểu đồ, thêm cả SMC trên vàng | 21,4 | 100% | 170 | 65R |
| v5.30: 9 biểu đồ, không có SMC trên vàng | 18,3 | 100% | 131 | 45R |
| v5.30: 10 biểu đồ, mọi lệnh có TP | 21,4 | 100% | 164 | 62R |
| v5.40: 9 biểu đồ, để yên, không có SMC trên vàng | 18,3 | 100% | 124 | 57R |
| **v5.40: 10 biểu đồ, để yên (vốn từ 10.000 USD)** | **21,4** | **100%** | **154** | **64R** |

SMC thắng 20-30% số lệnh, vài lệnh dài gánh phần còn lại. Ba biểu đồ SMC cộng lại lỗ 45R năm 2024 và 15R năm 2025.

Mô hình giờ chốt Tokyo đang lỗ trong năm 2026 (USDJPY -15R tới 09/10). Lệnh bán phải khớp đúng 9:55 giờ Tokyo, nên cần VPS.

Mô phỏng chạy chính mã EA qua lớp giả lập trong `simulator/`, không phải Strategy Tester. Đã đối chiếu với năm lần chạy Strategy Tester: mọi lệnh cùng ngày, cùng chiều, tương quan R từ 0,94 đến 1,00. Kết quả thật nhiều khả năng thấp hơn.

## Vốn mỗi lệnh

Mặc định `InpSizing = SIZE_KELLY`:

`cỡ lệnh = InpKellyFrac × lợi thế / E[R²] × phần vốn còn được phép lỗ`

- Lợi thế ban đầu là số đo 16 năm chia đôi, sau đó tự cập nhật theo nhật ký.
- Phần được phép lỗ là khoảng cách tới sàn `InpTotalDDPct`. Đang lãi thì không tăng quá mức ban đầu.
- Lợi thế về 0 thì bot chuyển sang lệnh ảo.

Mô phỏng 179 giai đoạn 12 tháng, 6 biểu đồ của v5.00 chung một tài khoản:

| Cách tính vốn | Lãi giữa | Sụt vốn, mức 95% | Chạm -8% |
|---|---|---|---|
| Cố định 0,25% | +26% | 11,0% | 1% |
| Cố định 1% | +102% | 30,6% | 41% |
| **Kelly (mặc định)** | **+23%** | **6,8%** | **0%** |

## Cài đặt

1. Chép `mql5/TTFM_MemoryBot.mq5` vào `MQL5/Experts`, mở bằng MetaEditor, nhấn F7.
2. Làm theo sheet **Triển khai** trong `docs/Thiet ke bot ICT TTFM.xlsx`.

## Trước khi backtest

Strategy Tester dùng lịch phiên hiện tại của sàn cho cả giai đoạn. Vào tuần nghỉ lễ, kết quả sẽ thiếu ngày. Kiểm Specification > Sessions trước, hoặc xem dòng "CANH BAO" của bot trong tab Journal.

## Thư mục

| Thư mục | Nội dung |
|---|---|
| `mql5/` | Mã EA |
| `docs/` | Excel thiết kế, kết quả, tham số, lộ trình |
| `simulator/` | Chuyển MQL5 sang C++ để chạy thử ngoài MT5 |
| `research/` | Mã đo các ý tưởng trước khi đưa vào bot |
| `results/` | Danh sách lệnh mô phỏng theo phiên bản |

## Chạy thử nhanh (Linux, cần g++ và Python 3 có numpy)

```bash
./simulator/test.sh
```

Lệnh này tạo giá ngẫu nhiên, chạy EA và kiểm 29 điều kiện. Nó kiểm mã, không đo lợi thế.

Với dữ liệu của bạn: `./simulator/bot du_lieu_m3.csv sym=XAUUSD out=ket_qua bp=0.5 slipbp=0.5`. Mỗi dòng gồm `giờ_UTC(giây),mở,cao,thấp,đóng,khối_lượng`.

## Ra phiên bản mới

1. Sửa mã, tăng `#property version`, ghi vào `CHANGELOG.md`.
2. Chạy `./simulator/test.sh`. Tắt phần mới thì kết quả phải giống hệt bản cũ.
3. Commit rồi gắn tag, ví dụ `git tag -a v5.40 -m "v5.40"`.

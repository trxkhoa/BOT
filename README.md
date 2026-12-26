# TTFM MemoryBot

EA cho MetaTrader 5, tự động hoàn toàn. Bot ghi mỗi phân tích thành văn bản, kể cả lệnh bị bỏ qua, rồi tự chấm lại khi có kết quả.

**Trạng thái:** v4.10, đang chờ backtest lại trong MT5. Bản 4.00 đã biên dịch và chạy được. Chưa dùng với tiền thật.

## Mô hình theo mã

| Mã | Mô hình | Ghi chú |
|---|---|---|
| XAUUSD | Phá vùng Á, lọc theo nến D1 | Mặc định |
| USDJPY | Phá vùng Á | Mặc định |
| NAS100 / USTEC | Vùng nhiễu, lọc khoảng trống mở cửa | Mặc định |
| NAS100 / USTEC | ICT 10h | Biểu đồ thứ hai, `InpPair = PAIR_ICT_10H` |
| NAS100 / USTEC | CRT + ABS | Biểu đồ thứ ba, `InpPair = PAIR_CRT_ABS`, chỉ chạy ảo |
| SP500 / US500 | ICT 10h | Mặc định |

Mã khác chỉ được phân tích và theo dõi ảo.

## Kết quả mô phỏng 2010-2026

R là số tiền rủi ro của một lệnh. Đã trừ spread và trượt giá giả định, chưa trừ commission.

| Bộ biểu đồ | Lệnh mỗi tuần | Ngày có lệnh | R mỗi năm | Sụt lớn nhất |
|---|---|---|---|---|
| v2.00: ICT 10h | 0,7 | 12% | 7 | 27R |
| v3.00: 4 biểu đồ | 8,5 | 99,5% | 45 | 30R |
| v4.00: 5 biểu đồ | 12,1 | 99,5% | 70 | 32R |
| **v4.10: 5 biểu đồ (đề xuất)** | **11,2** | **99,4%** | **71** | **26R** |
| v4.10: 4 biểu đồ, không vàng (vốn nhỏ) | 7,5 | 98,4% | 40 | 45R |

Mô phỏng chạy chính mã EA qua lớp giả lập trong `simulator/`, không phải Strategy Tester. Đã đối chiếu với một lần chạy MT5 thật: trùng 106/106 ngày, tương quan 0,99. Kết quả thật nhiều khả năng thấp hơn.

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

Lệnh này tạo giá ngẫu nhiên, chạy EA và kiểm 7 điều kiện. Nó kiểm mã, không đo lợi thế.

Với dữ liệu của bạn: `./simulator/bot du_lieu_m3.csv sym=XAUUSD out=ket_qua bp=0.5 slipbp=0.5`. Mỗi dòng gồm `giờ_UTC(giây),mở,cao,thấp,đóng,khối_lượng`.

## Ra phiên bản mới

1. Sửa mã, tăng `#property version`, ghi vào `CHANGELOG.md`.
2. Chạy `./simulator/test.sh`. Tắt phần mới thì kết quả phải giống hệt bản cũ.
3. Commit rồi gắn tag, ví dụ `git tag -a v4.10 -m "v4.10"`.

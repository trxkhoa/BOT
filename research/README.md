# Mã nghiên cứu

Lưu lại để biết từng con số được đo thế nào. Các script Python đọc dữ liệu giá theo đường dẫn trên máy đã chạy, nên cần sửa đường dẫn trước khi dùng. Dữ liệu giá không nằm trong kho này.

| Tệp | Dùng để |
|---|---|
| `ict.cpp` | Các mô hình ICT (v2.00) |
| `dly.cpp`, `noise.cpp` | Phá vùng theo giờ, vùng nhiễu (v3.00) |
| `crt.cpp` | CRT, TBS, ABS (v4.00) |
| `synth.cpp` | Tạo giá ngẫu nhiên để phát hiện lỗi nhìn trước tương lai |
| `ctx.py`, `c8.py`, `tabs5.py` | Ghép CRT + ABS vào lệnh, bảng kết quả v4.00 |
| `m1.py` đến `m4.py`, `be5.py` | Dời SL về entry, SL chạy theo, lọc khoảng trống (v4.10) |
| `mt5_*.py` | Đọc báo cáo Strategy Tester và so với mô phỏng |
| `final5.py`, `cap.py` | Gộp biểu đồ v4.10, tính cho vốn nhỏ |
| `final4.py` | Gộp các biểu đồ, mô phỏng luật quỹ |
| `v5/n1.py` đến `v5/n9.py`, `v5/lib7.py`, `v5/judas.py` | Khoảng trống mở cửa, macro, khung nhỏ, phá vùng trước giờ mở cửa (v5.00) |
| `v5/kelsim.cpp`, `v5/kelport2.py`, `v5/kel4.py` | Kelly: lấy lại mẫu, 6 biểu đồ chung một tài khoản |
| `v5/real.py` | Áp các cách tính vốn lên lệnh trong báo cáo MT5 |
| `v5/final7.py` | Gộp biểu đồ v5.00 |
| `v51/fx*.py` | Gộp nguồn giá 11 cặp tiền, chỉnh đồng hồ dữ liệu theo tuần (v5.10) |
| `v51/scan.cpp`, `v51/nullfx.py`, `v51/f2.py` | Quét 3.366 cách vào lệnh mỗi cặp, so với giá ngẫu nhiên |
| `v51/f4.py` đến `v51/f8.py` | ICT 10h, giờ trong ngày, xu hướng nhiều ngày, sức mạnh đồng tiền trên cặp tiền |
| `v51/f11.py`, `v51/g1.py`, `v51/g4.py`, `v51/g7.py` | Giờ chốt Tokyo: đo, thử độ nhạy, thử lịch giả |
| `v51/cmpfx.py` | So lệnh của bot với bản nghiên cứu |
| `v51/final8.py`, `v51/kel8.py`, `v51/propX.cpp`, `v51/prop8.py` | Gộp biểu đồ, Kelly, thi quỹ v5.10 |

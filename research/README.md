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

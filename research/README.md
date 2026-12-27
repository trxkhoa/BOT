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
| `v52/smc.cpp`, `v52/L.py`, `v52/s1.py`, `v52/a1.py` | Đo 8 cách vào lệnh SMC nguyên bản trên 4 mã (v5.20) |
| `v52/ctx.py`, `v52/s2.py`, `v52/a3.py`, `v52/a4.py` | Ghép bối cảnh, quét 941.900 cách kết hợp, so với giá ngẫu nhiên |
| `v52/smcx.cpp`, `v52/X.py`, `v52/x1.py` đến `v52/x4.py` | Ba thiết lập cuối cùng, thử phá từng thiết lập |
| `v52/cmpx.py` | So lệnh của bot với bản nghiên cứu |
| `v52/lean.py` | Chấm 5 điều kiện SMC và 5 điều kiện ICT cho từng lệnh cũ |
| `v52/final9.py`, `v52/kel9.py`, `v52/propX9.cpp`, `v52/prop9.py` | Gộp biểu đồ, Kelly, thi quỹ v5.20 |
| `v53/tpx.cpp`, `v53/T.py`, `v53/M.py` | Phát lại từng lệnh trên nến M1 với mọi cặp SL, TP và cách dời SL (v5.30) |
| `v53/A.py` đến `v53/D.py`, `v53/near.py` | Xếp hạng, so giữa các thị trường, chọn trên 2010-2018 rồi thử trên 2019-2026 |
| `v53/cmp53.py`, `v53/ext.py` | So v5.20 với v5.30, nguồn Oanda, phí gấp đôi, giá ngẫu nhiên, khởi động lại |
| `v53/run53.sh`, `v53/extra53.sh`, `v53/reg53.sh` | Các lệnh chạy bot: 10 biểu đồ, phép thử phụ, đối chiếu với bản cũ |
| `v53/final10.py`, `v53/var53.py`, `v53/kel10.py`, `v53/propX10.cpp`, `v53/prop10.py` | Gộp biểu đồ, TP gần/vừa/xa, Kelly, thi quỹ v5.30 |
| `v54/Q.py`, `v54/q1.py`, `v54/q2.py`, `v54/q3.py` | Bản đồ thanh khoản, so các cách chọn vùng làm TP, để yên và có dời SL (v5.40). Cần các tệp trong `v53/` |
| `v54/q4.py`, `v54/q5.py` | Kelly theo RR; TP ở thanh khoản so với TP cùng khoảng cách đặt ngẫu nhiên |
| `v54/q6.py`, `v54/q7.py`, `v54/q8.py` | Thử lại mức SL khi để yên, bảng tổng hợp |
| `v54/cmp54.py`, `v54/ext11.py`, `v54/reg54.sh` | So bot với bản phát lại, các phép thử phụ, đối chiếu với v5.30 |
| `v54/final11.py`, `v54/prior11.py`, `v54/kel11.py`, `v54/kf11.py`, `v54/prop11.py`, `v54/propX11.cpp` | Gộp biểu đồ, Kelly, thi quỹ cho ba cách thoát lệnh |
| `v541/reg55b.sh`, `v541/brake11.py` | Đối chiếu v5.41 với v5.40; thử tự cắt nửa Kelly khi kết quả kém (v5.41) |

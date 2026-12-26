# Nhật ký thay đổi

R là số tiền rủi ro của một lệnh. Kết quả đã trừ spread và trượt giá giả định, chưa trừ commission.

## v4.00 (26/12/2026)

Thêm
- `InpGoldD1`: lọc cú phá vùng Á của vàng đi ngược nến D1 vừa đóng ngoài vùng nến trước. Mặc định `D1_SKIP` (bỏ), `D1_HALF` (nửa rủi ro), `D1_OFF` (tắt).
- Đọc CRT khung D1, H4, H1 và ABS (hấp thụ khối lượng) khung M15. Ghi vào mỗi phân tích và cột `crt_abs` của tệp dữ liệu.
- Mô hình `PAIR_CRT_ABS` cho NAS100, mặc định chỉ chạy ảo (`InpCrtReal = false`).
- `InpAbsVol`: ngưỡng khối lượng để gọi là hấp thụ.

Sửa
- Khi MT5 khởi động lại lúc đang có lệnh, bot đọc lại số tiền rủi ro đã ghi (cột `rui_ro_usd`), nên R trong nhật ký không còn bị lệch.

Kết quả mô phỏng 2010-2026
- Vàng: trung bình mỗi lệnh từ +0,10R lên +0,16R.
- Bộ 5 biểu đồ: 12,1 lệnh mỗi tuần, 99,5% số ngày có lệnh, 70R mỗi năm, sụt lớn nhất 32R.

Tương thích
- Đặt `InpGoldD1 = D1_OFF` thì mọi lệnh giống hệt v3.00.
- Mẫu nhớ của vàng và USDJPY có thêm trạng thái D1, nên thống kê bộ nhớ bắt đầu lại từ nhật ký mới.

## v3.00 (25/12/2026)

Thêm
- Mô hình phá vùng Á (vàng, USDJPY) và vùng nhiễu (NAS100).
- `InpPair = AUTO`: bot tự chọn mô hình theo mã. Mã chưa kiểm chứng chỉ chạy ảo (`InpTestedOnly`).
- `InpMaxCostR`: bỏ lệnh khi spread quá lớn so với khoảng SL.

Sửa
- Ngày lễ Mỹ đóng cửa sớm không còn giữ lệnh qua đêm.

Kết quả mô phỏng 2010-2026
- Bộ 4 biểu đồ: 8,5 lệnh mỗi tuần, 99,5% số ngày có lệnh, 45R mỗi năm, sụt lớn nhất 30R.

## v2.00 (24/12/2026)

Thêm
- Mô hình ICT 10h cho NAS100 và SP500: quét đỉnh/đáy phiên trước, phá cấu trúc, FVG, khung 10:00-11:00 New York, thứ Hai đến thứ Tư.

Kết quả mô phỏng 2010-2026
- 0,7 lệnh mỗi tuần, trung bình +0,18R mỗi lệnh.

## v1.00 (24/12/2026)

- Mô hình Fractal (nến 2, nến 3, CISD) trên vàng H4-M15.
- Bộ nhớ phân tích bằng văn bản, lệnh ảo cho setup bị bỏ qua, tự chấm lại khi có kết quả.

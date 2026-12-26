# Nhật ký thay đổi

R là số tiền rủi ro của một lệnh. Kết quả đã trừ spread và trượt giá giả định, chưa trừ commission.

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

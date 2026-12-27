# Nhật ký thay đổi

R là số tiền rủi ro của một lệnh. Kết quả đã trừ spread và trượt giá giả định, chưa trừ commission.

## v5.41 (27/12/2026)

Bản sửa lỗi theo danh sách rà soát. Quy tắc vào lệnh, SL, TP và số đo Kelly không đổi.

Sửa
- Đóng lệnh hoặc xóa lệnh chờ thất bại: đợi 60 giây nếu sàn đóng cửa, 3 giây với lỗi khác, thay vì gửi lại mỗi tick. Áp dụng cho mọi cách đóng, kể cả `InpMaxHoldHTF`.
- Chạm giới hạn lỗ tổng mà lần đóng đầu tiên thất bại: tiếp tục thử đóng. Trước đây bot khóa rồi để vị thế chạy tiếp.
- `InpMaxOpenRisk` tính cả lệnh chờ của các biểu đồ.
- Khóa chung giữa các biểu đồ trong cùng một MT5: xếp hàng gửi lệnh, xét lại tổng rủi ro ngay trước khi gửi.
- Lot làm tròn theo bước lot của sàn. Với bước 0,001, bản cũ đặt trung bình 0,31% thay vì 0,25%.
- Sàn chỉ khớp một phần: rủi ro và R tính theo khối lượng thật.
- Vị thế hiện chậm: đợi tối đa nửa giây để đọc giá khớp.
- ICT 10h nạp 45 ngày lịch sử thay vì 21 (khi `InpExit = 0`).
- Khởi động lại không dựng lệnh ảo ngược chiều từ tín hiệu có SL sai phía.

Thêm
- Nhật ký ghi giá khớp và mức trượt theo R. Biểu đồ hiện cảnh báo khi kết quả kém hơn hẳn số đo gốc. Nhắc mô hình đang chạy khi gắn AUTO lên USDJPY.
- Bộ giả lập: từ chối đóng lệnh, khớp một phần, lệnh chờ của biểu đồ khác, bước lot, khóa chung. Sáu bài kiểm tra mới.

Không đổi, có lý do
- R vẫn chia cho rủi ro dự kiến, để trượt giá hiện ra như một khoản phí. Chia cho rủi ro sau khớp thì Kelly tăng cược 1-5%.
- Giới hạn số lệnh mỗi ngày của mô hình giờ chốt: thử mức 1 lệnh cho kết quả giống hệt mức 2.
- Tự cắt nửa Kelly khi z < -2: lãi và sụt vốn gần như không đổi trong mô phỏng.

Kiểm tra: khi sàn khớp lệnh bình thường, 15 lần chạy cho kết quả giống hệt v5.40.

## v5.40 (27/12/2026)

Thêm
- `InpExit`, một công tắc cho cách thoát lệnh: 0 = như v5.30, 1 = đặt rồi để yên (mặc định), 2 = TP ở vùng thanh khoản, vẫn dời SL.
- Bản đồ thanh khoản: đỉnh/đáy của 60 phiên, đỉnh/đáy tuần, swing H1 trong 240 giờ, chỉ giữ mức chưa bị quét. Input `InpLiqMinR`, `InpLiqMaxADR`, `InpLiqDays`, `InpLiqH1`.
- Nhật ký ghi các vùng thanh khoản phía trước và vùng được chọn làm TP. Tệp dữ liệu thêm cột `moc_tp`.
- Mỗi cách thoát lệnh có tệp nhật ký và số đo ban đầu cho Kelly riêng.
- `simulator/check_liq.py`: đối chiếu từng TP với nến gốc.

Đổi
- Mặc định không còn dời SL và không thoát sớm. Muốn như cũ: `InpExit = 0`.
- Nạp 120 ngày lịch sử khi dùng vùng thanh khoản, tự giảm để không vượt "Max bars in chart" của MT5 (xin quá thì `CopyRates` trả về -1). Bot in số phiên đã nạp lúc khởi động.

Kết quả mô phỏng 2010-11/2026, 10 biểu đồ

| Cách thoát | Chạm TP | Thắng | R mỗi năm | t-stat | Sụt lớn nhất | Chuỗi thua | Kelly 10.000 USD: lãi giữa / sụt mức 95% |
|---|---|---|---|---|---|---|---|
| 0. Theo phương pháp | 5,1% | 44% | 164 | 9,6 | 62R | 14 | +40% / 8,2% |
| 1. Đặt rồi để yên | 5,5% | 41% | 154 | 9,0 | 64R | 25 | +29% / 8,1% |
| 2. Thanh khoản, có dời SL | 5,2% | 44% | 155 | 9,6 | 52R | 15 | +36% / 7,7% |

Kiểm tra
- `InpExit = 0` giống hệt v5.30 ở 11 lần chạy, có cả Kelly.
- 21.043 mức TP do bot chọn: 0 mức sai khi đối chiếu với nến gốc.
- Bot và bản phát lại viết riêng: 18.647 lệnh, lệch trung bình 0,05R.

Đã thử và loại
- TP ở vùng thanh khoản gần nhất từ 1R: chạm TP 19% nhưng lãi mỗi năm giảm khoảng một phần tư.
- Kelly đổi theo RR của từng lệnh: vốn tăng chậm hơn khoảng 8% ở 2019-2026.
- Bỏ lệnh NAS100 khi phía trước không còn thanh khoản: tốt ở 2010-2018, ngược lại ở 2023-2026.
- Giữ lệnh qua ngày tới khi chạm SL hoặc TP: chỉ USDJPY và lệnh bán giờ chốt khá hơn.

## v5.30 (27/12/2026)

Thêm
- Mọi lệnh gửi lên sàn đều có TP, lấy theo mốc của chính phương pháp:

| Mô hình | TP | Input |
|---|---|---|
| Phá vùng Á, SMC thiết lập 2 | 6 lần độ rộng vùng Á, từ biên bị phá | `InpTPAsia` |
| Vùng nhiễu | 0,6 biên độ ngày từ entry (2R) | `InpTPNoise` |
| Trước giờ mở cửa | 7 lần độ rộng vùng, từ biên bị phá | `InpTPPre` |
| ICT 10h | Giữa biên độ ngày trước (cũ: 2R) | `InpTPIct` |
| Giờ chốt Tokyo | Mua: đáy phiên + 1,5 biên độ ngày. Bán: đỉnh phiên - 1 biên độ ngày | `InpTPFixBuy`, `InpTPFixSell` |
| SMC thiết lập 1 | Đỉnh/đáy ngày trước ở phía đối diện | `InpTPSmc1` |
| SMC thiết lập 3 | 2 biên độ ngày từ đáy/đỉnh phiên | `InpTPSmc3` |
| CRT+ABS (ảo) | Phía đối diện của nến 1 | `InpTPCrt` |

- TP không gần hơn `InpTPMinR` (1R). Nhật ký ghi rõ mốc và RR. Vị thế thiếu TP (sàn từ chối, hoặc mở bằng bản cũ) được đặt bổ sung.
- Input `InpPreSL`, `InpPreBE_R` cho mô hình trước giờ mở cửa.

Đổi
- Trước giờ mở cửa: SL 0,3 biên độ ngày (cũ: phía đối diện của vùng), về entry ở 1R (cũ: 1,5R). t-stat 3,7 lên 4,6; nguồn Oanda 1,9 lên 3,1.
- USDJPY giờ chốt, lệnh mua: `InpFixBuySL` 0,30 lên 0,50. t-stat cả mô hình 6,9 lên 7,7.
- Số đo ban đầu cho Kelly cập nhật theo bản này.
- Vùng nhiễu nạp 120 ngày lịch sử thay vì 45, để đủ 14 mẫu ở mỗi mốc khi dữ liệu thiếu nến.

Bỏ
- `InpAsiaTP_R`, thay bằng `InpTPAsia`.

Kết quả mô phỏng 2010-11/2026, 10 biểu đồ
- 5% số lệnh chạm TP. 164R mỗi năm (v5.20: 170R), t-stat 9,1 lên 9,6, sụt lớn nhất 65R còn 62R, chuỗi thua dài nhất 18 còn 14.
- Riêng việc thêm TP: 170R thành 168R mỗi năm. Phần cải thiện chính đến từ hai thay đổi SL.
- Kelly, vốn 10.000 USD: lãi giữa mỗi năm +34% lên +40%, sụt vốn mức 95% 8,8% còn 8,2%.

Đã thử và loại
- TP gần (1 lần vùng, 1R...): tỷ lệ thắng 44% lên 49% nhưng chỉ còn 83R mỗi năm.
- Cặp SL và TP tốt nhất của 2010-2018 trong 33.957 cách: 11 trên 12 mô hình kém bản 5.30 ở 2019-2026.
- TP ở đỉnh/đáy cũ gần nhất (thanh khoản) cho phá vùng Á và trước giờ mở cửa.
- EURUSD: SMC có TP vẫn -0,13R trên 3.076 lệnh.

Tương thích
- Đặt mọi `InpTP...` = 0, `InpPreSL = 0`, `InpPreBE_R = 1.5`, `InpFixBuySL = 0.3` thì 12 lần chạy cho nhật ký kết quả giống hệt v5.20 (ICT 10h so với TP tắt).

## v5.20 (27/12/2026)

Thêm
- Mô hình `PAIR_SMC`, khung M1, ba thiết lập:
  - SMC1 QUETNGAY (NAS100 hai chiều, US500 chỉ mua): giá vượt đáy/đỉnh ngày trước, CHoCH M5 quay lại, vào khi giá hồi về mép FVG. 18:00-9:30 New York.
  - SMC2 PHACAUTRUC (vàng): giá mới vượt một phía của vùng Á, BOS hoặc CHoCH M15 cùng phía. 0:00-15:00 New York.
  - SMC3 QUETSWING (vàng): giá đã vượt đỉnh/đáy ngày trước, nến M15 quét swing ngược chiều rồi đóng lại. 6:00-11:00 New York.
- Nhãn SMC hoặc ICT cho mọi lệnh: trong comment lệnh (`SMC | SMC2 PHACAUTRUC | S4 I2`), trên biểu đồ, trong nhật ký, trong CSV (`nhan`, `dieu_kien_smc`, `dieu_kien_ict`). Cuối backtest có tổng kết riêng từng nhãn.
- Input `InpSmcSetups`, `InpSmcSwing`, `InpSmcMinSL`, `InpSmcBE_R`, `InpSmcTime1`, `InpSmcTime2`, `InpSmcTime3`, `InpSmcUS500Sell`.
- `PAIR_AUTO` chọn `PAIR_SMC` cho EURUSD, chỉ chạy ảo.

Kết quả mô phỏng 2010-11/2026
- Vàng 2.703 lệnh, +0,18R (2019-2026 +0,11R). NAS100 524 lệnh, +0,49R. US500 285 lệnh, +0,38R. Tỷ lệ thắng 20-30%.
- Từ 7 lên 10 biểu đồ: 17,3 lên 21,4 lệnh mỗi tuần, 115R lên 170R mỗi năm, sụt lớn nhất 44R lên 65R.
- Ba biểu đồ SMC cộng lại lỗ 45R năm 2024 và 15R năm 2025, lãi 103R năm 2026.
- SMC trên vàng tương quan 0,68 theo ngày với phá vùng Á. Chỉ nên dùng khi vốn từ 10.000 USD.

Đã thử và loại
- SMC nguyên bản (BOS/CHoCH, order block, FVG, OTE, breaker, quét swing) trên M15 và H1: lỗ sau phí ở cả vàng, NAS100, US500, EURUSD.
- EURUSD: 180.000 cách kết hợp, không cách nào giữ được lãi. Ba thiết lập của bot cho -0,13R trên 3.072 lệnh.
- Dùng nhãn SMC/ICT để lọc hoặc tăng cỡ lệnh: hai nhãn lãi như nhau.
- Bán US500 theo SMC1: gần 0, chỉ chạy ảo.

Tương thích
- Tám biểu đồ của v5.10 cho cùng lệnh, cùng kết quả. CSV có thêm ba cột ở cuối, đọc được nhật ký cũ.

Giới hạn đã biết
- Khởi động lại EA khi lệnh đang mở thì dòng "đi xa nhất có lợi/bất lợi" trong nhật ký chỉ tính từ lúc khởi động lại. Lệnh và R không đổi.

## v5.10 (27/12/2026)

Thêm
- Mô hình `PAIR_FIX`, giờ chốt tỷ giá Tokyo, khung M1. Ngày 10, 15, 20, 25, 30 (lùi về trước khi trùng ngày nghỉ Nhật): mua USDJPY từ 0:00 đến 9:55, bán USDJPY, EURJPY, GBPJPY từ 9:55 đến 15:00 giờ Tokyo.
- Input `InpFixDays`, `InpFixBuy`, `InpFixSell`, `InpFixBuySL`, `InpFixSellSL`, `InpFixEnd`.
- Lịch ngày nghỉ của Nhật tính ngay trong bot, khớp thư viện `holidays` cho 2007-2030.
- `PAIR_AUTO` chọn `PAIR_FIX` cho EURJPY và GBPJPY.

Kết quả mô phỏng 12/2007 đến 10/2026
- USDJPY 2.073 lệnh, +0,19R; EURJPY 1.104 lệnh, +0,13R; GBPJPY 1.091 lệnh, +0,11R.
- Cùng cách vào lệnh nhưng dời lịch 1-4 ngày hoặc chạy vào ngày thường: từ -0,09R đến +0,07R.
- Thêm USDJPY giờ chốt: 97R lên 115R mỗi năm, sụt lớn nhất 47R còn 44R.
- Năm 2026 đang lỗ: USDJPY -15R, EURJPY -3R, GBPJPY -4R. USDJPY từ 2023 chỉ còn +0,07R mỗi lệnh.
- Lệnh bán khớp trễ một phút thì mất khoảng một phần ba lợi thế.

Đã thử và loại
- 3.366 cách vào lệnh trên mỗi cặp: EURUSD, GBPUSD, AUDUSD, USDCAD, USDCHF, EURGBP, CHFJPY không hơn giá ngẫu nhiên sau phí.
- Lọc theo sức mạnh đồng tiền, ICT 10h trên 11 cặp, theo xu hướng nhiều ngày, bán EURUSD buổi sáng châu Âu.

Tương thích
- Sáu biểu đồ của v5.00 cho nhật ký giống hệt.

## v5.00 (27/12/2026)

Thêm
- Mô hình `PAIR_PREOPEN` cho NAS100, khung M1: vùng 8:30-9:30 New York, sau 9:30 nến M1 đóng ngoài vùng thì vào theo chiều phá. Input `InpPreRange`, `InpPreLast`, `InpPreMaxADR`.
- Vốn mỗi lệnh theo Kelly: `InpSizing`, `InpKellyFrac`, `InpKellyMaxPct`, `InpKellyN0`. Mỗi phân tích ghi thêm dòng VỐN: lợi thế ước tính, phần còn được lỗ, độ lệch so với số đo.
- `InpMaxOpenRisk = 1.5`: tổng rủi ro đang mở của mọi biểu đồ chạy bot này.

Đổi
- `InpSizing = SIZE_KELLY` là mặc định. `InpRiskPct` chỉ có tác dụng khi chọn `SIZE_FIXED`.
- `InpMaxLot` từ 5 lên 50, để không cắt cỡ lệnh US500.

Kết quả mô phỏng 2010-2026
- Trước giờ mở cửa: 3.372 lệnh, +0,12R mỗi lệnh (2010-2018 +0,10R, 2019-2022 +0,18R, 2023-2026 +0,10R).
- Bộ 6 biểu đồ: 15,2 lệnh mỗi tuần, 97R mỗi năm. Sụt lớn nhất khi cộng R ngang nhau tăng từ 26R lên 47R; với Kelly, mức sụt 95% chỉ từ 6,4% lên 6,8%.

Đã thử và loại
- 624 tổ hợp khung giờ, khung nến M1-M5 và bộ lọc theo lời ICT: nhóm tốt nhất 2010-2018 (+0,19R) còn -0,01R ở 2023-2026.
- ICT 10h khung M2, vùng nhiễu xét mỗi 5-15 phút, vào lại lần hai, đánh lấp khoảng trống mở cửa.

Đối chiếu với MT5
- Bốn báo cáo 2026 của bản 4.10: 374/374 lệnh cùng ngày cùng chiều với mô phỏng.

Tương thích
- `InpSizing = SIZE_FIXED` thì mọi lệnh của 6 biểu đồ cũ giống hệt v4.10.

## v4.10 (26/12/2026)

Thêm
- `InpBE_R = 1.5`, `InpBE_Off = 0.05`: lãi 1,5R thì dời SL về entry cộng 0,05R. Áp dụng cho phá vùng Á, ICT 10h, CRT+ABS.
- `InpNoiseTrail = 1.0`: vùng nhiễu chạm +1R thì SL về entry, sau đó chạy theo sau giá 1R.
- `InpNoiseGap = true`: vùng nhiễu chỉ vào cùng chiều khoảng trống mở cửa.
- `InpSessionExit = true`: đóng lệnh 5 phút trước khi sàn nghỉ, không vào lệnh khi còn dưới 30 phút.
- Cảnh báo khi lịch phiên của sàn đang bị rút ngắn, vì Strategy Tester áp lịch hiện tại cho cả giai đoạn.

Sửa
- Sàn đang đóng cửa thì không gửi lệnh đóng ở mỗi tick nữa.
- Lệnh ảo dùng cùng cách dời SL với lệnh thật, để so được với nhau.

Kết quả mô phỏng 2010-2026
- NAS100 vùng nhiễu: từ +0,08R lên +0,13R mỗi lệnh, sụt lớn nhất từ 22R còn 11R.
- Bộ 5 biểu đồ: 11,2 lệnh mỗi tuần, 71R mỗi năm, sụt lớn nhất 26R (v4.00: 32R).

Đối chiếu với MT5
- Backtest USTECm 2026 của bản 4.00: mô phỏng trùng 106/106 ngày, tương quan R 0,99.

Tương thích
- `InpBE_R = 0`, `InpNoiseTrail = 0`, `InpNoiseGap = false` thì mọi lệnh giống hệt v4.00.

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

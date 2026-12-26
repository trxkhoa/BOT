#!/usr/bin/env bash
# Thử nhanh trên giá ngẫu nhiên: chạy được, ghi nhật ký, tắt mở giữa chừng không đổi kết quả
set -e
cd "$(dirname "$0")"
./build.sh
mkdir -p out
python3 make_sample.py out/sample.csv 2000 2
python3 make_sample.py out/sample_m1.csv 20000 2 1 1
OPT="bp=0.5 slipbp=0.5 bal=100000 InpTotalDDPct=0 InpDailyLossPct=0 InpMaxLot=5000 InpSizing=0 InpRiskPct=0.25"
./bot out/sample.csv sym=XAUUSD out=out/xau $OPT
./bot out/sample.csv sym=XAUUSD out=out/xau_restart restart=1000 live=1 InpServerTZ=1 $OPT   # chế độ chạy thật: đọc lại nhật ký khi khởi động
./bot out/sample.csv sym=NAS100 out=out/nas $OPT
./bot out/sample.csv sym=NAS100 InpPair=8 out=out/crtabs $OPT
./bot out/sample.csv sym=EURUSD out=out/eur InpPair=5 $OPT
./bot out/sample.csv sym=NAS100 sess=2 out=out/nas_le $OPT   # lịch phiên Giáng sinh
./bot out/sample_m1.csv sym=NAS100 InpPair=9 contract=1 out=out/pre $OPT
./bot out/sample_m1.csv sym=NAS100 InpPair=9 contract=1 out=out/pre_restart restart=997 live=1 InpServerTZ=1 $OPT
./bot out/sample.csv sym=XAUUSD out=out/kelly bp=0.5 slipbp=0.5 bal=100000 InpDailyLossPct=0   # Kelly mặc định
./bot out/sample_m1.csv sym=NAS100 InpPair=9 contract=1 out=out/kelly0 bp=9 slipbp=5 bal=100000 InpMaxCostR=9 InpKellyN0=20 InpDailyLossPct=0   # phí quá cao, lợi thế phải về 0
./bot out/sample_m1.csv sym=USDJPY InpPair=10 contract=1 out=out/fix $OPT
./bot out/sample_m1.csv sym=USDJPY InpPair=10 contract=1 out=out/fix_restart restart=997 live=1 InpServerTZ=1 $OPT
./bot out/sample_m1.csv sym=EURJPY contract=1 out=out/fix_ej $OPT
ok() { echo "ĐẠT  $1"; }; bad() { echo "LỖI  $1"; exit 1; }
n() { grep -c "$2" "$1" || true; }
[ "$(n out/xau.csv '^KETQUA')" -gt 100 ] && ok "có lệnh phá vùng Á" || bad "không có lệnh phá vùng Á"
[ "$(n out/xau.csv 'ngược nến D1')" -gt 0 ] && ok "bộ lọc D1 hoạt động" || bad "bộ lọc D1 không chặn lệnh nào"
[ "$(n out/crtabs.csv ';THAT;')" -eq 0 ] && ok "CRT+ABS chỉ chạy ảo" || bad "CRT+ABS vào lệnh thật"
[ "$(n out/eur.csv ';THAT;')" -eq 0 ] && ok "mã chưa kiểm chứng chỉ chạy ảo" || bad "mã chưa kiểm chứng vào lệnh thật"
a=$(grep '^KETQUA' out/xau.csv | cut -d';' -f2-5 | sort | md5sum); b=$(grep '^KETQUA' out/xau_restart.csv | cut -d';' -f2-5 | sort | md5sum)
[ "$a" = "$b" ] && ok "tắt mở giữa chừng cho cùng kết quả" || bad "tắt mở giữa chừng làm đổi kết quả"
[ "$(n out/nas.csv 'SL chạy theo')" -gt 0 ] && [ "$(n out/xau.csv 'SL về entry')" -gt 0 ] && ok "dời SL hoạt động" || bad "không thấy lệnh nào dời SL"
[ "$(grep '^KETQUA' out/nas_le.csv | grep ';THAT;' | grep -c 'sang phiên mới')" -eq 0 ] && ok "lịch lễ không làm treo lệnh" || bad "lệnh bị treo qua ngày nghỉ"
[ "$(n out/pre.csv ';THAT;')" -gt 100 ] && ok "có lệnh phá vùng trước giờ mở cửa (M1)" || bad "không có lệnh trước giờ mở cửa"
a=$(grep '^KETQUA' out/pre.csv | cut -d';' -f2-5 | sort | md5sum); b=$(grep '^KETQUA' out/pre_restart.csv | cut -d';' -f2-5 | sort | md5sum)
[ "$a" = "$b" ] && ok "khung M1: tắt mở giữa chừng cho cùng kết quả" || bad "khung M1: tắt mở làm đổi kết quả"
awk -F';' '/^PHANTICH/ && $6=="VAOLENH" && $28+0>510 {x=1} END{exit x}' out/kelly.csv && ok "Kelly không vượt trần 0,5% vốn" || bad "Kelly vượt trần"
[ "$(n out/kelly0.csv 'Kelly = 0')" -gt 0 ] && ok "hết lợi thế thì chuyển sang lệnh ảo" || bad "hết lợi thế mà vẫn vào lệnh thật"
[ "$(n out/fix.csv ';THAT;')" -gt 60 ] && ok "có lệnh giờ chốt Tokyo" || bad "không có lệnh giờ chốt Tokyo"
awk -F';' '/^PHANTICH/ {split($2,a,"_"); h=a[2]; if(h!="00:00-M" && h!="09:55-B") x=1} END{exit x}' out/fix.csv && ok "giờ chốt Tokyo: chỉ mua lúc 0:00, bán lúc 9:55" || bad "vào lệnh sai giờ Tokyo"
[ "$(grep '^PHANTICH' out/fix_ej.csv | grep -c -- '-M;')" -eq 0 ] && [ "$(n out/fix_ej.csv ';THAT;')" -gt 30 ] && ok "EURJPY tự chọn mô hình giờ chốt và chỉ bán" || bad "EURJPY sai mô hình"
a=$(grep '^KETQUA' out/fix.csv | cut -d';' -f2-5 | sort | md5sum); b=$(grep '^KETQUA' out/fix_restart.csv | cut -d';' -f2-5 | sort | md5sum)
[ "$a" = "$b" ] && ok "giờ chốt Tokyo: tắt mở giữa chừng cho cùng kết quả" || bad "giờ chốt Tokyo: tắt mở làm đổi kết quả"

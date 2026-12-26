#!/usr/bin/env bash
# Thử nhanh trên giá ngẫu nhiên: chạy được, ghi nhật ký, tắt mở giữa chừng không đổi kết quả
set -e
cd "$(dirname "$0")"
./build.sh
mkdir -p out
python3 make_sample.py out/sample.csv 2000 2
OPT="bp=0.5 slipbp=0.5 bal=100000 InpTotalDDPct=0 InpDailyLossPct=0 InpMaxLot=5000 InpRiskPct=0.25"
./bot out/sample.csv sym=XAUUSD out=out/xau $OPT
./bot out/sample.csv sym=XAUUSD out=out/xau_restart restart=1000 live=1 InpServerTZ=1 $OPT   # chế độ chạy thật: đọc lại nhật ký khi khởi động
./bot out/sample.csv sym=NAS100 out=out/nas $OPT
./bot out/sample.csv sym=NAS100 InpPair=8 out=out/crtabs $OPT
./bot out/sample.csv sym=EURUSD out=out/eur InpPair=5 $OPT
./bot out/sample.csv sym=NAS100 sess=2 out=out/nas_le $OPT   # lịch phiên Giáng sinh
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

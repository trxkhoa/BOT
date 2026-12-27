#!/usr/bin/env bash
# Thử nhanh trên giá ngẫu nhiên: chạy được, ghi nhật ký, tắt mở giữa chừng không đổi kết quả
set -e
cd "$(dirname "$0")"
./build.sh
mkdir -p out
python3 make_sample.py out/sample.csv 2000 2
python3 make_sample.py out/sample_m1.csv 20000 2 1 1
OPT="bp=0.5 slipbp=0.5 bal=100000 InpTotalDDPct=0 InpDailyLossPct=0 InpMaxLot=5000 InpSizing=0 InpRiskPct=0.25 InpExit=0"   # InpExit=0: cách thoát lệnh của bản 5.30
HOLD="${OPT/InpExit=0/InpExit=1}"; LIQM="${OPT/InpExit=0/InpExit=2}"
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
SMC="InpPair=11 contract=1"
./bot out/sample_m1.csv sym=XAUUSD $SMC out=out/smc_x $OPT
./bot out/sample_m1.csv sym=XAUUSD $SMC out=out/smc_x_restart restart=997 live=1 InpServerTZ=1 $OPT
./bot out/sample_m1.csv sym=NAS100 $SMC out=out/smc_n $OPT
./bot out/sample_m1.csv sym=NAS100 $SMC out=out/smc_n_restart restart=997 live=1 InpServerTZ=1 $OPT
./bot out/sample_m1.csv sym=US500 $SMC out=out/smc_s $OPT
./bot out/sample_m1.csv sym=EURUSD contract=1 out=out/smc_e $OPT
./bot out/sample.csv sym=XAUUSD out=out/notp InpTPAsia=0 $OPT   # tắt TP để so với bản cũ
./bot out/sample.csv sym=XAUUSD out=out/yen_xau $HOLD   # đặt rồi để yên, TP ở vùng thanh khoản
./bot out/sample.csv sym=XAUUSD out=out/yen_xau_restart restart=1000 live=1 InpServerTZ=1 $HOLD
./bot out/sample.csv sym=NAS100 out=out/yen_nas $HOLD
./bot out/sample_m1.csv sym=NAS100 InpPair=9 contract=1 out=out/yen_pre $HOLD
./bot out/sample_m1.csv sym=XAUUSD $SMC out=out/yen_smc $HOLD
./bot out/sample_m1.csv sym=XAUUSD $SMC out=out/yen_smc_restart restart=997 live=1 InpServerTZ=1 $HOLD
./bot out/sample.csv sym=XAUUSD out=out/tk_xau $LIQM   # TP ở vùng thanh khoản, vẫn dời SL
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
[ "$(grep '^KETQUA' out/smc_x.csv | grep ';THAT;' | grep -c 'SMC2')" -gt 50 ] && [ "$(grep '^KETQUA' out/smc_x.csv | grep ';THAT;' | grep -c 'SMC1')" -eq 0 ] && ok "SMC trên vàng chạy thiết lập 2, 3" || bad "SMC trên vàng sai thiết lập"
[ "$(grep '^KETQUA' out/smc_n.csv | grep ';THAT;' | grep -c 'SMC1')" -gt 10 ] && [ "$(grep '^KETQUA' out/smc_n.csv | grep ';THAT;' | grep -c 'SMC[23]')" -eq 0 ] && ok "SMC trên NAS100 chạy thiết lập 1" || bad "SMC trên NAS100 sai thiết lập"
[ "$(grep '^KETQUA' out/smc_s.csv | grep ';THAT;' | grep -c -- '-B;')" -eq 0 ] && [ "$(grep '^KETQUA' out/smc_s.csv | grep -c -- '-B;')" -gt 0 ] && ok "SMC trên US500: lệnh bán chỉ chạy ảo" || bad "SMC trên US500 bán thật"
[ "$(n out/smc_e.csv ';THAT;')" -eq 0 ] && [ "$(n out/smc_e.csv '^KETQUA.*SMC')" -gt 0 ] && ok "EURUSD: SMC chỉ chạy ảo" || bad "EURUSD vào lệnh thật"
for k in x n; do   # R khi đọc lại từ nhật ký có thể lệch 0,001 vì làm tròn giá
r() { grep '^KETQUA' $1 | cut -d';' -f2,3,5,6,7,10 | sort; }
[ "$(r out/smc_$k.csv | md5sum)" = "$(r out/smc_${k}_restart.csv | md5sum)" ] && paste -d';' <(grep '^KETQUA' out/smc_$k.csv | sort | cut -d';' -f4) <(grep '^KETQUA' out/smc_${k}_restart.csv | sort | cut -d';' -f4) | awk -F';' '{d=$1-$2; if(d*d>0.000005) x=1} END{exit x}' && ok "SMC ($k): tắt mở giữa chừng cho cùng kết quả" || bad "SMC ($k): tắt mở làm đổi kết quả"
done
python3 check_labels.py out/*.csv && ok "mọi lệnh có nhãn SMC hoặc ICT" || bad "có lệnh thiếu nhãn"
python3 check_tp.py out/*.csv && ok "mọi lệnh thật có TP đúng phía, không gần hơn 1R" || bad "có lệnh thiếu TP"
[ "$(grep '^KETQUA' out/notp.csv | grep -c ';TP;')" -eq 0 ] && [ "$(n out/notp.csv '^KETQUA')" -gt 100 ] && ok "tắt được TP để so với bản cũ" || bad "InpTPAsia = 0 mà vẫn chạm TP"
[ "$(cat out/yen_*.csv | grep -c 'SL về entry\|SL chạy theo\|quay lại vùng nhiễu')" -eq 0 ] && [ "$(cat out/yen_*.csv | grep -c '^KETQUA')" -gt 1000 ] && ok "để yên: không lệnh nào bị dời SL hay thoát sớm" || bad "để yên mà vẫn can thiệp"
S=out/sample.csv; M=out/sample_m1.csv
python3 check_liq.py $S out/yen_xau.csv $S out/yen_nas.csv $M out/yen_pre.csv $M out/yen_smc.csv $S out/tk_xau.csv && ok "TP thanh khoản đúng bằng đỉnh/đáy có thật, chưa bị quét" || bad "TP thanh khoản sai mức"
for k in xau smc; do
a=$(grep '^KETQUA' out/yen_$k.csv | cut -d';' -f2,3,5,6,7,10 | sort | md5sum); b=$(grep '^KETQUA' out/yen_${k}_restart.csv | cut -d';' -f2,3,5,6,7,10 | sort | md5sum)
[ "$a" = "$b" ] && ok "để yên ($k): tắt mở giữa chừng cho cùng kết quả" || bad "để yên ($k): tắt mở làm đổi kết quả"
done
[ "$(n out/tk_xau.csv 'SL về entry')" -gt 0 ] && ok "chế độ thanh khoản có dời SL hoạt động" || bad "chế độ 2 không dời SL"

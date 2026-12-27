cd /home/claude/data/ea2; mkdir -p v54o v54r v54c 
C="bal=100000000 InpTotalDDPct=0 InpDailyLossPct=0 InpMaxLot=50000000 InpSizing=0 InpRiskPct=0.25 slipbp=0.5 InpExit=1"
b(){ ./bot54a "$@" $C >/dev/null; }
( b eurjpy_m1.csv sym=EURJPY contract=1 bp=.8 out=v54/fx_ej; b gbpjpy_m1.csv sym=GBPJPY contract=1 bp=1.0 out=v54/fx_gj
  b vxau_m3.csv sym=XAUUSD bp=.5 out=v54o/xau; b vnas_m3.csv sym=NAS100 bp=.5 out=v54o/nas; b vnas_m1.csv sym=NAS100 InpPair=9 contract=1 bp=.5 out=v54o/pre; b vnas_m3.csv sym=NAS100 InpPair=4 bp=.5 out=v54o/nasict; b vspx_m3.csv sym=US500 bp=.7 out=v54o/spxict
  b vxau_m1.csv sym=XAUUSD InpPair=11 contract=1 bp=.5 out=v54o/smc_xau; b vnas_m1.csv sym=NAS100 InpPair=11 contract=1 bp=.5 out=v54o/smc_nas; b vspx_m1.csv sym=US500 InpPair=11 contract=1 bp=.7 out=v54o/smc_spx ) &
( b eurusd_m1.csv sym=EURUSD contract=1 InpTestedOnly=false bp=.8 out=v54/smc_eu
  for s in rnas rn11; do b ${s}_m3.csv sym=NAS100 bp=.5 out=v54r/${s}_nas; b ${s}_m1.csv sym=NAS100 InpPair=9 contract=1 bp=.5 out=v54r/${s}_pre; b ${s}_m1.csv sym=XAUUSD InpPair=11 contract=1 bp=.5 out=v54r/${s}_smcx; b ${s}_m1.csv sym=NAS100 InpPair=11 contract=1 bp=.5 out=v54r/${s}_smcn; b ${s}_m3.csv sym=XAUUSD bp=.5 out=v54r/${s}_xau; b ${s}_m3.csv sym=NAS100 InpPair=4 bp=.5 out=v54r/${s}_ict; b ${s}_m1.csv sym=USDJPY InpPair=10 contract=1 bp=.7 out=v54r/${s}_fx; done ) &
wait
C2="${C/slipbp=0.5/slipbp=1.0}"
( ./bot54a xau_m1.csv sym=XAUUSD InpPair=11 contract=1 bp=1 out=v54c/smc_xau $C2; ./bot54a nas_m1.csv sym=NAS100 InpPair=11 contract=1 bp=1 out=v54c/smc_nas $C2; ./bot54a nas_m1.csv sym=NAS100 InpPair=9 contract=1 bp=1 out=v54c/pre $C2; ./bot54a nas_m3.csv sym=NAS100 bp=1 out=v54c/nas $C2; ./bot54a xau_m3.csv sym=XAUUSD bp=1 out=v54c/xau $C2 ) >/dev/null &
( ./bot54a spx_m1.csv sym=US500 InpPair=11 contract=1 bp=1.4 out=v54c/smc_spx $C2; ./bot54a usdjpy_m1.csv sym=USDJPY InpPair=10 contract=1 bp=1.4 out=v54c/fx_uj $C2; ./bot54a jpy_m3.csv sym=USDJPY bp=1.4 out=v54c/jpy $C2; ./bot54a nas_m3.csv sym=NAS100 InpPair=4 bp=1 out=v54c/nasict $C2; ./bot54a spx_m3.csv sym=US500 bp=1.4 out=v54c/spxict $C2 ) >/dev/null &
wait
# khởi động lại mỗi 997 nến, năm 2023
R="live=1 InpServerTZ=1 from=1672531200 to=1704067200"
( for k in "xau_m3 XAUUSD 5" "nas_m3 NAS100 6" "nas_m1 NAS100 9" "usdjpy_m1 USDJPY 10"; do set -- $k; ./bot54a $1.csv sym=$2 InpPair=$3 contract=1 bp=.5 $C $R out=v54/rs_$2_$3; ./bot54a $1.csv sym=$2 InpPair=$3 contract=1 bp=.5 $C $R restart=997 out=v54/rs_$2_$3_r; done ) >/dev/null &
( for k in "xau_m1 XAUUSD 11" "nas_m1 NAS100 11" "spx_m3 US500 4" "jpy_m3 USDJPY 5"; do set -- $k; ./bot54a $1.csv sym=$2 InpPair=$3 contract=1 bp=.5 $C $R out=v54/rs_$2_$3; ./bot54a $1.csv sym=$2 InpPair=$3 contract=1 bp=.5 $C $R restart=997 out=v54/rs_$2_$3_r; done ) >/dev/null &
wait
echo XONG

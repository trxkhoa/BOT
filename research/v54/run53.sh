# ./run53.sh <thư mục> [tham số thêm]
cd /home/claude/data/ea2; D=$1; shift; B=${BOT:-./bot}; mkdir -p $D
C="bal=100000000 InpTotalDDPct=0 InpDailyLossPct=0 InpMaxLot=50000000 InpSizing=0 InpRiskPct=0.25 slipbp=0.5"
( $B xau_m1.csv sym=XAUUSD InpPair=11 contract=1 bp=.5 out=$D/smc_xau $C "$@"; $B nas_m1.csv sym=NAS100 InpPair=11 contract=1 bp=.5 out=$D/smc_nas $C "$@"; $B nas_m1.csv sym=NAS100 InpPair=9 contract=1 bp=.5 out=$D/pre $C "$@"; $B nas_m3.csv sym=NAS100 bp=.5 out=$D/nas $C "$@"; $B xau_m3.csv sym=XAUUSD bp=.5 out=$D/xau $C "$@" ) &
( $B spx_m1.csv sym=US500 InpPair=11 contract=1 bp=.7 out=$D/smc_spx $C "$@"; $B usdjpy_m1.csv sym=USDJPY InpPair=10 contract=1 bp=.7 out=$D/fx_uj $C "$@"; $B jpy_m3.csv sym=USDJPY bp=.7 out=$D/jpy $C "$@"; $B nas_m3.csv sym=NAS100 InpPair=4 bp=.5 out=$D/nasict $C "$@"; $B spx_m3.csv sym=US500 bp=.7 out=$D/spxict $C "$@" ) &
wait

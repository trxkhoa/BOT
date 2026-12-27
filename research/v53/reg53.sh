cd /home/claude/data/ea2; mkdir -p r53
C="bal=100000 InpTotalDDPct=0 InpDailyLossPct=0 InpMaxLot=5000 InpSizing=0 InpRiskPct=0.25 slipbp=0.5"
O="InpTPAsia=0 InpTPNoise=0 InpTPPre=0 InpTPIct=0 InpTPFixBuy=0 InpTPFixSell=0 InpTPSmc1=0 InpTPSmc3=0 InpTPCrt=0 InpPreSL=0 InpPreBE_R=1.5 InpFixBuySL=0.3"
one(){ n=$1; shift; ./bot_v52 "$@" $C out=r53/${n}_a InpTP_R=1000 >/dev/null; ./bot "$@" $C $O out=r53/${n}_b >/dev/null; a=$(grep '^KETQUA' r53/${n}_a.csv|md5sum|cut -c1-10); b=$(grep '^KETQUA' r53/${n}_b.csv|md5sum|cut -c1-10); echo $n $(grep -c '^KETQUA' r53/${n}_a.csv) $a $b $([ $a = $b ] && echo GIONG || echo KHAC); }
( one xau xau_m3.csv sym=XAUUSD bp=.5; one nasict nas_m3.csv sym=NAS100 InpPair=4 bp=.5; one pre nas_m1.csv sym=NAS100 InpPair=9 contract=1 bp=.5; one smcx xau_m1.csv sym=XAUUSD InpPair=11 contract=1 bp=.5; one crt nas_m3.csv sym=NAS100 InpPair=8 bp=.5 InpCrtReal=1 ) &
( one jpy jpy_m3.csv sym=USDJPY bp=.7; one spx spx_m3.csv sym=US500 bp=.7; one fx usdjpy_m1.csv sym=USDJPY InpPair=10 contract=1 bp=.7; one smcn nas_m1.csv sym=NAS100 InpPair=11 contract=1 bp=.5; one nas nas_m3.csv sym=NAS100 bp=.5; one c3 xau_m3.csv sym=XAUUSD InpPair=1 bp=.5 from=1640995200 ) &
wait

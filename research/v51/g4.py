from g1 import *
G=gdays()
print('== mua trước giờ chốt: thử giờ bắt đầu và SL, USDJPY')
for a in ((22,0),(23,0),(0,0),(1,0),(2,0),(3,0),(4,0)):
    D0=G-pd.Timedelta(days=1) if a[0]>12 else G
    for k in (.2,.3,.45):
        d=trade('uj',D0,a,(9,55),1,.7,adrk=k,entry_day=1 if a[0]>12 else 0);print(a,k,gg(d),'bp',gg(d,'bpnet')[7:18])
print('== bán sau: lệch phút vào, USDJPY, thoát 12:00 và 15:00')
for m in ((9,50),(9,53),(9,54),(9,55),(9,56),(9,57),(10,0),(10,5)):
    print(m,[gg(trade('uj',G,m,b,-1,.7,adrk=.2))[7:36] for b in ((10,20),(12,0),(15,0))])
print('== bán sau: giờ thoát'); 
for b in ((10,5),(10,20),(11,0),(11,30),(12,0),(13,0),(14,0),(15,0),(16,0),(17,0),(19,0)): print(b,[gg(trade(s,G,(9,55),b,-1,C_[s],adrk=.2)) for s in ('uj','ej','gj')])
print('== phí gấp đôi'); 
for s in ('uj','ej','gj'): print(s,[gg(trade(s,G,(9,55),b,-1,2*C_[s],slip=1,adrk=.2)) for b in ((12,0),(15,0))])
print('== theo từng ngày trong tháng, USDJPY bán 9:55->15:00')
for k in (5,10,15,20,25,30): print(k,gg(trade('uj',gdays(days=(k,)),(9,55),(15,0),-1,.7,adrk=.2)))
print('== nguồn khác: Axi EURJPY/GBPJPY/CHFJPY đã là MT5; USDJPY = EURJPY/EURUSD Axi 2010-2025')

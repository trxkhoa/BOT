from kelport211 import *
a_=a[(a.tin>='2010-12-01')]
O={}
SETS={'7 biểu đồ (7 bộ)':K[:7],'9 biểu đồ (+ SMC NAS100, SP500)':K[:7]+K[10:12],'10 biểu đồ (+ SMC vàng)':K[:7]+K[9:12],'12 biểu đồ':K}
for cap0 in (100000,10000,2500):
    print('##',cap0)
    for nm,L in SETS.items(): O[cap0,nm]=summ(nm,lambda s,e:run2(1.,cap0,s,e,grow=False,models=L),st=pd.date_range('2011-01-01','2025-10-01',freq='MS'))
print('## lợi thế một nửa, 100k')
for nm,L in SETS.items(): O['half',nm]=summ(nm,lambda s,e:run2(1.,100000,s,e,grow=False,models=L,edge=.5),st=pd.date_range('2011-01-01','2025-10-01',freq='MS'))
print('## 2023 tới nay, 100k')
for nm,L in SETS.items(): z=run2(1.,100000,'2023-01-01','2026-10-09',grow=False,models=L);O['23',nm]=z;print(nm,{k:(round(v,3) if not isinstance(v,dict) else v) for k,v in z.items() if k in('ret','dd','n','rk','pm')})
pickle.dump(O,open(P_+'kel11_%d.pkl'%MODE+'','wb'))

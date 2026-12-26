from kelport2 import *
A5=[m for m in K if m!=K[3]];O={}
for cap in (100000,10000):
    for ed in (1.,.5):
        for nm,ms in (('5 biểu đồ (không có mô hình mới)',A5),('6 biểu đồ',K)): O[cap,ed,nm]=summ(f'{cap} lợi thế {ed:.0%} {nm}',lambda s,e:run2(1.,cap,s,e,grow=False,models=ms,edge=ed))
st=pd.date_range('2023-01-01','2025-11-01',freq='MS')
for nm,ms in (('5 biểu đồ',A5),('6 biểu đồ',K)): O['2023',nm]=summ(f'từ 2023 {nm}',lambda s,e:run2(1.,100000,s,e,grow=False,models=ms),st)
for nm,ms in (('5 biểu đồ',A5),('6 biểu đồ',K)): z=run2(1.,100000,'2010-12-01',None,grow=False,models=ms);print(nm,'16 năm liền',round(z['ret'],3),'DD',round(z['dd'],3))
pickle.dump(O,open(P_+'addq.pkl','wb'))

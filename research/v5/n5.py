from ctx import *
from n3 import L
import numpy as np
print('== NAS: vùng lân cận')
for a in (240,300,360,420,450,480,495,510,525,540,555):
    d=D1('nas',bp=.5,slip=.5,r0=a,r1=570,mode=1,sl=0);print(f'{a//60}:{a%60:02d}-9:30',L(d))
for b in (540,555,565,570,575,580,585,600): 
    d=D1('nas',bp=.5,slip=.5,r0=480,r1=b,mode=1,sl=0);print(f'8:00-{b//60}:{b%60:02d}',L(d))
print('== nguồn/chỉ số khác, vùng 8:00-9:30')
for s,bp in (('vnas',.5),('vfnq',.5),('fnq',.5),('onas',.5),('spx',.7),('vspx',.7),('vfes',.7),('fes',.7),('vrut',1.5),('orut',1.5),('dax',.7),('fts',1),('cac',1.2),('nik',2.5),('wti',4),('xau',.5),('jpy',.7),('eur',.7)):
    for a in (420,480,510):
        try: d=D1(s,bp=bp,slip=.5,r0=a,r1=570,mode=1,sl=0)
        except Exception as ex: print(s,'lỗi');break
        if len(d)>150: print(f'{s:5s} {a//60}:{a%60:02d}',L(d),d.y.min(),d.y.max())
print('== giá ngẫu nhiên')
for s in ('rnas','rn11','rn12','rn13','rn14'):
    d=D1(s,bp=0,slip=0,r0=480,r1=570,mode=1,sl=0);print(s,L(d))
print('== biến thể SL/last/max/giờ đóng NAS 8:00-9:30')
for k in (dict(sl=1),dict(sl=2,fa=.2),dict(sl=2,fa=.3),dict(last=600),dict(last=630),dict(last=660),dict(last=720),dict(last=840),dict(max=2),dict(mode=0,k=1),dict(mode=0,k=5),dict(mode=0,k=15),dict(flat=690),dict(flat=780),dict(flat=900),dict(bp=0,slip=0),dict(bp=1,slip=1)):
    p=dict(bp=.5,slip=.5,r0=480,r1=570,mode=1,sl=0);p.update(k);d=D1('nas',**p);print(k,L(d))
d=D1('nas',bp=.5,slip=.5,r0=480,r1=570,mode=1,sl=0)
print(d.groupby('y').rt.agg(['mean','size','sum']).round(3).T.to_string());print(d.groupby('dow').rt.agg(['mean','size']).round(3).T.to_string());print(d.groupby('dir').rt.agg(['mean','size']).round(3).T.to_string());print(d.groupby(pd.cut(d['mod'],[569,571,575,585,600,630,660,720,960])).rt.agg(['mean','size']).round(3).T.to_string());print(d.groupby(pd.qcut(d.rng,5)).rt.agg(['mean','size']).round(3).T.to_string())

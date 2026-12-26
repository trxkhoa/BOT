from ctx import *
from n3 import L
import numpy as np
print('== NAS vào theo nến đóng ngoài vùng; phí gấp đôi (1+1bp)')
for a in (450,480,510,525,540):
    for k in (1,2,3):
        for sl in (0,1):
            for (bp,sp_) in ((.5,.5),(1,1)):
                d=D1('nas',bp=bp,slip=sp_,r0=a,r1=570,mode=0,k=k,sl=sl,last=660);print(f'{a//60}:{a%60:02d} M{k} sl{sl} phí{bp+sp_}',L(d))
print('== ngẫu nhiên, vào theo nến đóng')
for s in ('rnas','rn11','rn12','rn13','rn14'):
    for a in (480,510):
        d=D1(s,bp=0,slip=0,r0=a,r1=570,mode=0,k=1,sl=0,last=660);print(s,a,L(d))
print('== nguồn khác')
for s in ('vnas','vfnq','spx','vspx','vfes','vrut'):
    for a in (480,510):
        for k in (1,):
            d=D1(s,bp=.5,slip=.5,r0=a,r1=570,mode=0,k=k,sl=0,last=660);p=d[d.y<2010].rt;print(s,a,L(d),'2005-09 %+.3f (%d)'%(p.mean(),len(p)) if len(p)>50 else '')

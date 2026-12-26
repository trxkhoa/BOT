from ctx import *
from n3 import L
import numpy as np
S=(('xau',.5),('vxau',.5),('jpy',.7),('oaj',1),('vej',1),('xag',4),('eur',.7),('gbp',.8),('aud',1.2),('nas',.5),('spx',.7))
print('== Phá vùng Á 20-24h: vào lại')
def by(d): return ' '.join(f'lần{k} {d[d.nth==k].rt.mean():+.3f}({(d.nth==k).sum()})' for k in (1,2,3) if (d.nth==k).sum()>50)
for s,bp in S[:6]:
    for mx in (1,2,3):
        d=D1(s,bp=bp,slip=.5,**A_,max=mx);print(f'{s:5s} max {mx}',L(d),by(d))
print('== Vùng khác, cùng cách phá (mode 1, SL phía đối diện, đóng 15:55)')
R={'18-20':(1080,1200),'19-22':(1140,1320),'19-24':(1140,0),'20-22':(1200,1320),'20-23':(1200,1380),'20-24':(1200,0),'0-2':(0,120),'0-3':(0,180),'2-4':(120,240),'2-5':(120,300),'5-8':(300,480),'8-9:30':(480,570),'9:30-10':(570,600),'9:30-10:30':(570,630),'12-13:30':(720,810)}
for s,bp in S:
    for r,(a,b) in R.items():
        try: d=D1(s,bp=bp,slip=.5,r0=a,r1=b,mode=1,sl=0)
        except Exception as ex: continue
        if len(d)<300: continue
        x=d.rt;t=x.mean()/x.std()*len(x)**.5
        if t>1.5: print(f'{s:5s} vùng {r:10s}',L(d))

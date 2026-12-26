# Lấp nửa khoảng trống mở cửa (ORG) theo lời ICT: 70% trong 30 phút đầu
from c4 import *
import numpy as np,pandas as pd
def day(s):
    a,v=bars(s);A=pd.DataFrame({k:np.asarray(a[k]) for k in ('t','o','h','l','c','sid','mod')});return A
R=[]
for s,bp in (('nas',.5),('spx',.7),('vfnq',.5),('vfes',.7)):
    A=day(s);r=A[(A['mod']>=570)&(A['mod']<975)];G=r.groupby('sid');pc=r[r['mod']<=974].groupby('sid').c.last();D=pd.DataFrame(dict(o=G.o.first(),n=G.size()));D['pc']=pc.shift(1);S=A.groupby('sid');D['atr']=(S.h.max()-S.l.min()).shift(1).rolling(14).mean();D=D.dropna();D['gap']=(D.o-D.pc)/D.atr;D['y']=pd.to_datetime(D.index,unit='D').year
    m=(D.o+D.pc)/2;f=r[r['mod']<600].groupby('sid');D['h30']=f.h.max();D['l30']=f.l.min();dd_=r[r['mod']<955].groupby('sid');D['hd']=dd_.h.max();D['ld']=dd_.l.min()
    D['hit30']=np.where(D.gap>0,D.l30<=m,D.h30>=m);D['hitd']=np.where(D.gap>0,D.ld<=m,D.hd>=m)
    b=pd.cut(D.gap.abs(),[0,.05,.1,.2,.4,9]);print('\n##',s,'n',len(D),'nửa khoảng trống được lấp trước 10:00: %.1f%%'%(100*D.hit30.mean()),'trong ngày %.1f%%'%(100*D.hitd.mean()),'theo kỳ',[round(100*D[(D.y>=p)&(D.y<=q)].hit30.mean()) for p,q in ((2010,2018),(2019,2022),(2023,2026))]);print(D.groupby(b,observed=True)[['hit30','hitd']].agg(['mean','size']).iloc[:,[0,1,2]].round(2).T.to_string())
    # giao dịch: vào 9:30 về phía giữa khoảng trống, TP=giữa, SL=k*khoảng cách tới TP, thoát 10:00 hoặc 15:55
    ix={k:g for k,g in r.groupby('sid')}
    for mn in (.05,.1,.2):
        for k in (1,1.5,2):
            for ex in (600,955):
                L=[];Y=[]
                for sid,q in D[D.gap.abs()>=mn].iterrows():
                    g=ix[sid];o=q.o;d=-1 if q.gap>0 else 1;tp=(o+q.pc)/2;dist=abs(o-tp);rk=k*dist;c=o*(bp+.5)/1e4;x=None
                    H,Lw,C,M=g.h.values,g.l.values,g.c.values,g['mod'].values
                    for i in range(len(g)):
                        if M[i]>=ex: x=(C[i-1]-o)*d;break
                        bad=(o-Lw[i])*d if d>0 else (H[i]-o);good=(H[i]-o) if d>0 else (o-Lw[i])
                        if bad>=rk: x=-rk-o*.5/1e4;break
                        if good>=dist: x=dist;break
                    if x is None: x=(C[-1]-o)*d
                    L.append((x-c)/rk);Y.append(q.y)
                L=np.array(L);Y=np.array(Y);p=lambda a,b:L[(Y>=a)&(Y<=b)].mean() if ((Y>=a)&(Y<=b)).sum()>30 else np.nan
                if s in('nas','spx'): print(f'  gap>={mn} SL={k}x thoát {ex//60}:{ex%60:02d} n{len(L)} thắng {(L>0).mean():.0%} TB {L.mean():+.3f} t{L.mean()/L.std()*len(L)**.5:+.1f} | {p(2010,2018):+.3f} {p(2019,2022):+.3f} {p(2023,2026):+.3f}')

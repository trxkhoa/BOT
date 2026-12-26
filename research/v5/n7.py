from m1 import *
from n3 import L
import numpy as np,pandas as pd
def PM(s,bp=.5,a=510,k=1,**q):
    p=dict(bp=bp,slip=.5,r0=a,r1=570,mode=0,k=k,sl=0,last=660);p.update(q);d=D1(s,**p).sort_values('t').reset_index(drop=True);d['x']=d.rt;return d
def feats(s,d):
    a,v=bars(s);A=pd.DataFrame({k:np.asarray(a[k]) for k in ('t','o','h','l','c','sid','mod')});g=A.groupby('sid')
    mo=A[A['mod']>=0][A['mod']<570].groupby('sid').o.first();mo_=A[(A['mod']>=0)&(A['mod']<570)].groupby('sid').o.first()
    on=A[(A['mod']>=1080)|(A['mod']<570)].groupby('sid');oh=on.h.max();ol=on.l.min()
    i=np.searchsorted(A.t.values,d.t.values);d['mido']=(d.entry-d.sid.map(mo_))*d.dir;d['gap']=(d.entry-d.pdc)*d.dir
    d['onb']=np.where(d.dir>0,d.entry-d.sid.map(oh),d.sid.map(ol)-d.entry)/d.atr
    hh=htf(a,1440,1080);j=np.maximum(np.searchsorted(hh.t1.values,d.t.values,side='right')-1,0);d['brk']=hh.brk.values[j]*d.dir.values;d['rk']=d.risk/d.atr
    return d
if __name__=='__main__':
    for s,bp in (('nas',.5),('vnas',.5),('spx',.7)):
        d=feats(s,PM(s,bp));print('\n##',s,L(d))
        F={'vùng <=0,3 ADR':d.rng<=.3,'vùng >0,3':d.rng>.3,'SL<=0,3':d.rk<=.3,'theo giá nửa đêm':d.mido>0,'ngược giá nửa đêm':d.mido<=0,'theo gap ngày trước':d.gap>0,'ngược gap':d.gap<=0,'phá đỉnh/đáy đêm':d.onb>0,'chưa phá':d.onb<=0,'D1 thuận':d.brk>0,'D1 trung tính':d.brk==0,'D1 ngược':d.brk<0,'vào<=9:35':d['mod']<=575,'vào 9:35-10':(d['mod']>575)&(d['mod']<=600),'vào>10':d['mod']>600}
        for n,m in F.items(): print(f'{n:20s}',L(d[m]))
        for lab,p in (('gốc',{}),('BE1.5',dict(be=1.5,off=.05)),('BE1',dict(be=1.,off=.05)),('BE2',dict(be=2.,off=.05)),('BE3',dict(be=3.,off=.05)),('trail2/2',dict(trail_b=2.,trail_k=2.)),('trail1/1',dict(trail_b=1.,trail_k=1.)),('trail3/2',dict(trail_b=3.,trail_k=2.)),('TP2',dict(tp=2.)),('TP3',dict(tp=3.)),('TP5',dict(tp=5.))):
            r,w=ap(s,d,bp,**p);print(f'{lab:10s}',line(r,d.y.values))

from c4 import *
from oos import flt,cand
from numba import njit
import pickle
@njit(cache=True)
def run(t,o,h,l,c,T,TE,DR,EP,RK,RT,ISSL,bp,slip,be,off,trail_b,trail_k,part_b,part_q,part_be,tp,tstop,tsx):
    n=len(T);R=np.empty(n);W=np.zeros(n)  # W: 1=BE/trail stop
    for k in range(n):
        i=np.searchsorted(t,T[k]);e=np.searchsorted(t,TE[k]);d=DR[k];ep=EP[k];rk=RK[k];s=-1e9;mx=-1e9;got=0.;rem=1.;done=False;pt=part_b>0;r=RT[k]
        last=e+1 if ISSL[k] else e
        for j in range(i+1,last):
            sp=o[j]*bp/1e4;sl=o[j]*slip/1e4/rk
            if d>0: O=(o[j]-ep)/rk;F=(h[j]-ep)/rk;A=(l[j]-ep)/rk;C_=(c[j]-ep)/rk
            else: O=(ep-o[j]-sp)/rk;F=(ep-l[j]-sp)/rk;A=(ep-h[j]-sp)/rk;C_=(ep-c[j]-sp)/rk
            if tstop>0 and j-i>=tstop and mx<tsx: r=got+rem*O;done=True;W[k]=2;break
            if A<=s: r=got+rem*(min(s,O)-sl);done=True;W[k]=1;break
            mx=max(mx,F)
            if tp>0 and F>=tp and A>-1: r=got+rem*tp;done=True;W[k]=3;break
            if pt and F>=part_b: got+=part_q*part_b;rem-=part_q;pt=False;s=max(s,off) if part_be else s
            if be>0 and mx>=be: s=max(s,off)
            if trail_b>0 and mx>=trail_b: s=max(s,mx-trail_k)
            if C_<=s: r=got+rem*(s-sl);done=True;W[k]=1;break
        if not done: r=got+rem*RT[k]
        R[k]=r
    return R,W
P0=dict(be=0.,off=0.,trail_b=0.,trail_k=0.,part_b=0.,part_q=0.,part_be=False,tp=0.,tstop=0,tsx=0.)
BX={}
def book():
    B={}
    for n in ('Vàng','USDJPY','NAS nhiễu','Vàng Oanda'):
        s,re,d=D[n];a,v=bars(s);d=d.sort_values('t').reset_index(drop=True);bp={'xau':.5,'jpy':.7,'nas':.5,'vxau':.5}[s]
        if n.startswith('Vàng'):
            hh=htf(a,1440,1080);j=np.maximum(np.searchsorted(hh.t1.values,d.t.values,side='right')-1,0);d=d[hh.brk.values[j]*d.dir.values>=0].reset_index(drop=True)
        d['x']=d.rt;B[n]=(s,d,bp)
    for n,s,bp in (('NAS ICT','nas',.5),('SPX ICT','spx',.7)):
        d=flt(cand(s,3,bp)).copy().sort_values('t').reset_index(drop=True);d['x']=d.r2;B[n]=(s,d,bp)
    return B
def ap(s,d,bp,slip=.5,**p):
    if s not in BX: a,v=bars(s);BX[s]=tuple(np.ascontiguousarray(np.asarray(a[k])) for k in ('t','o','h','l','c'))
    q={**P0,**p};return run(*BX[s],d.t.values.astype(np.int64),d.te.values.astype(np.int64),d.dir.values.astype(np.int64),d.entry.values.astype(float),d.risk.values.astype(float),d.x.values.astype(float),(d.x.values<-.95),bp,slip,q['be'],q['off'],q['trail_b'],q['trail_k'],q['part_b'],q['part_q'],q['part_be'],q['tp'],q['tstop'],q['tsx'])
def dd(x): c=np.cumsum(x);return float((np.maximum.accumulate(np.r_[0,c])[1:]-c).max())
def streak(x):
    m=k=0
    for v in x: k=k+1 if v<0 else 0;m=max(m,k)
    return m
def line(r,y,w=None):
    g=lambda a,b:r[(y>=a)&(y<=b)].mean() if ((y>=a)&(y<=b)).any() else np.nan
    return f'{r.mean():+.3f} t{r.mean()/r.std()*len(r)**.5:+.1f} | {g(2005,2009):+.3f} {g(2010,2018):+.3f} {g(2019,2022):+.3f} {g(2023,2025):+.3f} 26:{g(2026,2026):+.3f} | thắng {(r>0.02).mean():.0%} hòa {(abs(r)<=.06).mean():.0%} DD {dd(r):.0f} chuỗi {streak(r)}'
if __name__=='__main__':
    B=book()
    for n,(s,d,bp) in B.items():
        print('\n##',n,len(d),d.columns.tolist() if 'ICT' in n else '');y=d.y.values
        print('gốc            ',line(d.x.values,y));r,w=ap(s,d,bp);assert abs(r-d.x.values).max()<1e-9
        for lab,p in [(f'BE {b}R',dict(be=b)) for b in (.3,.5,.75,1.,1.5,2.,3.)]+[(f'BE {b}R +0.1',dict(be=b,off=.1)) for b in (.5,1.,1.5)]+[(f'trail {b}/{k}',dict(trail_b=b,trail_k=k)) for b,k in ((1.,1.),(1.5,1.),(2.,1.),(2.,1.5),(3.,1.5),(3.,2.))]+[(f'nửa {b}R BE',dict(part_b=b,part_q=.5,part_be=True)) for b in (1.,1.5,2.)]+[(f'nửa {b}R',dict(part_b=b,part_q=.5)) for b in (1.,2.)]+[(f'TP {b}',dict(tp=b)) for b in (1.,1.5,2.,3.,5.)]+[(f'dừng {m}p<{x}',dict(tstop=m,tsx=x)) for m,x in ((60,.3),(120,.3),(120,.5),(240,.5),(240,1.))]:
            r,w=ap(s,d,bp,**p);print(f'{lab:15s}',line(r,y),'dừng sớm %.0f%%'%(100*(w==1).mean()))

from dl import *
import pickle
def dd(x): e=np.r_[0,np.cumsum(x)];return (np.maximum.accumulate(e)-e).max()
def streak(x):
    m=c=0
    for v in x:
        c=c+1 if v<=0 else 0;m=max(m,c)
    return m
def desc(nm,d,c='rt'):
    d=d.sort_values('te');y=d.groupby('y')[c].sum();n=(d.te.max()-d.t.min())/86400/365.25
    print(f'{nm:30s} n{len(d)} {len(d)/n:.0f}/năm TB {d[c].mean():+.3f} t{st(d,c)[2]:+.1f} thắng {(d[c]>0).mean()*100:.0f}% R/năm {d[c].sum()/n:+.1f} sụt {dd(d[c].values):.1f}R chuỗi thua {streak(d[c].values)} năm âm {(y<0).sum()}/{len(y)}',{int(k):round(v,1) for k,v in y.items()})
A={}
for sl in (0,.5,1): A['xau',sl]=D1('xau',bp=.5,slip=sl,r0=1200,r1=0,mode=1,sl=0);A['jpy',sl]=D1('jpy',bp=.7,slip=sl,r0=1200,r1=0,mode=1,sl=0);A['nas1h',sl]=D1('nas',bp=.5,slip=sl,r0=570,r1=630,mode=2,sl=2,fa=.2)
if __name__=='__main__':
    for k,d in A.items(): desc(f'{k[0]} trượt {k[1]}bp',d)
    for tp in ('r2','r3','r5'): desc('xau TP '+tp,A['xau',.5],tp)
    d=A['xau',.5];h=(d['mod']//60).value_counts(normalize=True);print('giờ vào NY %',{int(k):round(v*100,1) for k,v in sorted(h.items())});print('theo giờ vào',d.groupby(d['mod']//60).rt.agg(['mean','size']).round(3).T.to_string())
    print('dow',d.groupby('dow').rt.mean().round(3).to_dict());print('thoát trong',((d.te-d.t)/3600).describe().round(1).to_dict())
    nw=((d['mod']>=508)&(d['mod']<=512))|((d['mod']>=598)&(d['mod']<=602))|((d['mod']>=838)&(d['mod']<=842));print('phút tin',nw.sum(),d[nw].rt.mean(),'còn lại',d[~nw].rt.mean())
    d['q']=pd.qcut(d.rng,5,labels=False);print('độ rộng vùng/ATR',d.groupby('q').agg(rng=('rng','median'),rt=('rt','mean')).round(3).T.to_string())
    print('theo số lần trong ngày (max=3)');e=D1('xau',bp=.5,slip=.5,r0=1200,r1=0,mode=1,sl=0,max=3);print(e.groupby('nth').rt.agg(['mean','size']).round(3).T.to_string())
    a=[A[k,.5].groupby('sid').rt.sum() for k in ('xau','jpy','nas1h')];M=pd.concat(a,axis=1);M.columns=['xau','jpy','nas1h'];print(M.corr().round(2).to_string())
    print('mua/bán',d.groupby(['dir',pd.cut(d.y,[2000,2018,2022,2030])],observed=True).rt.mean().round(3).to_dict())

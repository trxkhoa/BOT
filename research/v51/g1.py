# mô hình ngày Gotobi: mua trước giờ chốt Tokyo, bán sau giờ chốt. Có SL, phí, ngày nghỉ Nhật
from f11 import *
import holidays
JP=holidays.country_holidays('JP',years=range(2004,2028))
def bank(d): return d.weekday()>4 or d.date() in JP or (d.month==1 and d.day<=3) or (d.month==12 and d.day==31)
def gdays(a='2005-01-05',b='2026-10-08',days=(5,10,15,20,25,30)):
    r=set()
    for p in pd.period_range(a,pd.Timestamp(b)+pd.Timedelta(days=31),freq='M'):
        for k in days:
            x=pd.Timestamp(p.year,p.month,min(k,p.days_in_month))
            while bank(x): x-=pd.Timedelta(days=1)
            r.add(x)
    return pd.DatetimeIndex(sorted(x for x in r if pd.Timestamp(a)<=x<=pd.Timestamp(b)))
BARS={}
def bars_(s):
    if s not in BARS: a=np.fromfile(s+'.bin',dtype=DT);BARS[s]={k:a[k].copy() for k in ('t','o','h','l','c','sid')}
    return BARS[s]
_atr={}
def adr(s):
    if s not in _atr:
        a=bars_(s);g=pd.DataFrame({'h':a['h'],'l':a['l'],'s':a['sid']}).groupby('s');r=(g.h.max()-g.l.min());n=g.size();r=r[n>=300];_atr[s]=(r.index.values,r.rolling(14).mean().values)
    return _atr[s]
def trade(s,D,a,b,dir,bp,slip=.5,sl=.15,adrk=0,pre=0,tz='Asia/Tokyo',entry_day=0):
    B=bars_(s);T_,o,h,l=B['t'],B['o'],B['h'],B['l'];ta=loc(tz,D,*a);tb=loc(tz,D+pd.Timedelta(days=entry_day),*b);ix,ar=adr(s);out=[]
    for d,x,y in zip(D,ta,tb):
        i=np.searchsorted(T_,x);e=np.searchsorted(T_,y)
        if i>=len(T_) or T_[i]-x>600 or e>=len(T_) or T_[e]-y>1800: continue
        en=o[i];sp=en*bp/1e4;ep=en+(sp if dir>0 else 0)+dir*en*slip/1e4;q=np.searchsorted(ix,B['sid'][i])-1;A=ar[q] if q>=0 else np.nan
        if adrk and not A>0: continue
        R=adrk*A if adrk else en*sl/100;S=ep-dir*R;add=0 if dir>0 else sp
        if dir>0: k=np.flatnonzero(l[i:e]<=S)
        else: k=np.flatnonzero(h[i:e]+add>=S)
        if len(k): j=i+k[0];px_=S if j==i else (min(S,o[j]) if dir>0 else max(S,o[j]+add));x_=T_[j]+59
        else: px_=o[e]+add;x_=T_[e]
        z=slice(i,(i+k[0]+1) if len(k) else e);mae=dir*((l[z].min() if dir>0 else h[z].max()+add)-ep)/R;out.append((T_[i],x_,d,d.year,dir,ep,R,dir*(px_-ep)/R,dir*(px_-ep)/ep*1e4,max(mae,-1.2),A))
    return pd.DataFrame(out,columns=['t','te','d','y','dir','entry','risk','rt','bpnet','mae','atr'])
def gg(d,c='rt'):
    x=d[c];f=lambda v:'%+.3f'%v if c=='rt' else '%+.2f'%v
    o=' '.join(f(x[(d.y>=a)&(d.y<=b)].mean()) if ((d.y>=a)&(d.y<=b)).sum()>=20 else '  -  ' for a,b in PER);return f'n{len(d):5d} {f(x.mean())} t{x.mean()/x.std()*len(x)**.5:+.1f} kelly {x.mean()/(x**2).mean():.3f} | {o}'
if __name__=='__main__':
    G=gdays();print(len(G),'ngày Gotobi, khoảng',round(len(G)/21.75,1),'mỗi năm')
    allb=pd.DatetimeIndex([x for x in pd.date_range('2005-01-05','2026-10-08',freq='B') if not bank(x)]);N=allb.difference(G)
    for s in ('uj','ej','gj','cj'):
        c=C_[s];print('\n##',NMF[s],'phí',c,'+0.5')
        for lab,a,b,dr in (('bán 9:55->10:20',(9,55),(10,20),-1),('bán 9:55->10:30',(9,55),(10,30),-1),('bán 9:55->12:00',(9,55),(12,0),-1),('bán 9:55->15:00',(9,55),(15,0),-1),('mua 7:00->9:55',(7,0),(9,55),1),('mua 8:00->9:55',(8,0),(9,55),1),('mua 5:00->9:55',(5,0),(9,55),1),('mua 2:00->9:55',(2,0),(9,55),1),('mua 0:00->9:55',(0,0),(9,55),1)):
            for k in (.2,.3): d=trade(s,G,a,b,dr,c,adrk=k);print(f'{lab:18s} SL {k} ADR',gg(d),'| bp',gg(d,"bpnet")[:18],'|| ngày thường',gg(trade(s,N,a,b,dr,c,adrk=k))[:26])

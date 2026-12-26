# lợi suất quanh ba giờ chốt tỷ giá, theo giờ địa phương (không lệch vì đổi giờ mùa hè)
from f1 import *
PX={}
def px(s):
    if s not in PX: a=np.fromfile(s+'.bin',dtype=DT);PX[s]=(a['t'].astype(np.int64),np.log(a['o']))
    return PX[s]
def loc(tz,d,h,m):
    x=(d+pd.Timedelta(hours=h,minutes=m)).tz_localize(tz,ambiguous='NaT',nonexistent='NaT').tz_convert('UTC').tz_localize(None);v=((x-pd.Timestamp(0))/pd.Timedelta(seconds=1));return np.nan_to_num(np.asarray(v,float),nan=-1).astype(np.int64)
def at(s,t):
    T_,P=px(s);i=np.minimum(np.searchsorted(T_,t),len(T_)-1);return np.where(np.abs(T_[i]-t)<1200,P[i],np.nan)
def seg(s,tz,D,a,b): return (at(s,loc(tz,D,*b))-at(s,loc(tz,D,*a)))*1e4
def line(x,y,m=None):
    ok=np.isfinite(x)&(np.abs(x)<400)&(m if m is not None else True);x=x[ok];y=y[ok]
    return f'n{len(x):5d} {x.mean():+.2f} t{x.mean()/x.std()*len(x)**.5:+5.1f} |'+' '.join(('%+.2f'%x[(y>=p)&(y<=q)].mean() if ((y>=p)&(y<=q)).sum()>20 else '  -  ') for p,q in PER)
def gotobi(D):
    r=set()
    for p in pd.period_range(D[0],D[-1]+pd.Timedelta(days=31),freq='M'):
        for k in (5,10,15,20,25,30):
            x=pd.Timestamp(p.year,p.month,min(k,p.days_in_month))
            while x.dayofweek>4: x-=pd.Timedelta(days=1)
            r.add(x)
    return np.array([x in r for x in D])
D=pd.date_range('2005-01-10','2026-10-08',freq='B');G=gotobi(D);Y=D.year.values
me=pd.Series(D,index=D).groupby([D.year,D.month]).transform('max').values==D.values
if __name__=='__main__':
    print('### Tokyo 9:55')
    for s in ('uj','ej','gj','aj','cj','eu','gu','au','uc','uca'):
        for a,b in (((0,0),(9,55)),((9,55),(12,0)),((9,55),(15,0))): print(f'{NMF[s]} {a}->{b} GOTOBI',line(seg(s,'Asia/Tokyo',D,a,b),Y,G),'  KHÁC',line(seg(s,'Asia/Tokyo',D,a,b),Y,~G))
    print('### London')
    for s in C_:
        if s=='xau': continue
        for a,b in (((8,0),(13,0)),((9,0),(13,0)),((12,0),(16,0)),((13,0),(16,0)),((16,0),(21,0)),((16,0),(18,0))): print(f'{NMF[s]} {a}->{b} mọi ngày',line(seg(s,'Europe/London',D,a,b),Y),'  CUỐI THÁNG',line(seg(s,'Europe/London',D,a,b),Y,me))

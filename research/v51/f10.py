# Gotobi: USDJPY trước/sau giờ chốt Tokyo 9:55 JST; và giờ chốt London 16:00
from f1 import *
def px(s):
    a=np.fromfile(s+'.bin',dtype=DT);return pd.Series(np.log(a['o']),index=pd.to_datetime(a['t'],unit='s'))
S=px('uj');D=pd.date_range('2007-01-01','2026-10-08',freq='B')   # ngày làm việc Nhật (gần đúng, chưa trừ lễ)
def jst(d,h,m): return d+pd.Timedelta(hours=h-9,minutes=m)
def at(t): 
    i=S.index.searchsorted(t);i=np.minimum(i,len(S)-1);ok=np.abs((S.index[i]-t)/pd.Timedelta(minutes=1))<20;return np.where(ok,S.values[i],np.nan)
def gotobi(d):
    # ngày 5,10,15,20,25,30/cuối tháng; rơi cuối tuần thì lùi về thứ Sáu
    r=set()
    for p in pd.period_range(d[0],d[-1],freq='M'):
        for k in (5,10,15,20,25,30):
            x=pd.Timestamp(p.year,p.month,min(k,p.days_in_month))
            while x.dayofweek>4: x-=pd.Timedelta(days=1)
            r.add(x)
    return np.array([x in r for x in d])
G=gotobi(D);y=D.year
for (a,b) in (((0,0),(9,55)),((2,0),(9,55)),((5,0),(9,55)),((7,0),(9,55)),((8,0),(9,55)),((9,0),(9,55)),((9,55),(10,30)),((9,55),(12,0)),((9,55),(15,0))):
    r=(at(jst(D,*b))-at(jst(D,*a)))*1e4
    for n,m in (('gotobi',G),('ngày khác',~G)):
        x=r[m];yy=y[m];ok=np.isfinite(x)&(np.abs(x)<400);x=x[ok];yy=yy[ok];print(f'{a}->{b} {n:10s} n{len(x)} {x.mean():+.2f}bp t{x.mean()/x.std()*len(x)**.5:+.1f} |',' '.join('%+.2f'%x[(yy>=p)&(yy<=q)].mean() for p,q in PER))

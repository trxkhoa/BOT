import sys;sys.path.insert(0,'/home/claude/data/ea2')
from final4 import *
t=pd.read_pickle(P_+'tr5.pkl');A={}
px=pd.read_csv(P_+'nas_m3.csv',header=None,usecols=[0,4],names=['t','c']);sp=pd.read_csv(P_+'spx_m3.csv',header=None,usecols=[0,4],names=['t','c']);jp=pd.read_csv(P_+'jpy_m3.csv',header=None,usecols=[0,4],names=['t','c'])
K=[n for _,n,_ in NM];src={K[1]:jp,K[2]:px,K[3]:px,K[4]:sp}
# USD rủi ro của 1 lot theo giá hiện nay: SL% * giá * contract
NOW={K[1]:(100000,None,.01),K[2]:(1,27300.,.05),K[3]:(1,27300.,.05),K[4]:(1,7650.,.05)}
L=[]
for n in K[1:5]:
    q=t[t.model==n].sort_values('ny').copy();s=src[n];tt=((q.ny.dt.tz_localize('America/New_York',ambiguous='NaT',nonexistent='NaT').dt.tz_convert('UTC').dt.tz_localize(None)-pd.Timestamp('1970-01-01'))/pd.Timedelta(seconds=1)).fillna(0).values
    pr=s.c.values[np.maximum(np.searchsorted(s.t.values,tt)-1,0)];q['slp']=q.risk/pr;c,p,mn=NOW[n];q['usd1']=q.slp*(c if p is None else c*p);q['mn']=mn;L.append(q)
    r=q[q.y==2026];print(n,'SL%% 2026 trung vị %.3f%%'%(100*r.slp.median()),'USD rủi ro lot tối thiểu',round((r.usd1*mn).median(),2),'10%/90%',(r.usd1*mn).quantile([.1,.9]).round(2).tolist())
a=pd.concat(L)
def run(models,cap,rk,mx=.75):
    q=a[a.model.isin(models)&(a.ny>='2011')].sort_values('out').copy();want=cap*rk/100;lot=np.floor(want/q.usd1/.01)*.01;lot=np.where(lot<q.mn,q.mn,lot);risk=lot*q.usd1;ok=risk<=cap*mx/100;q=q[ok];risk=risk[ok];pnl=(q.R*risk);yrs=(q.ny.max()-q.ny.min()).days/365.25;c=np.cumsum(pnl.values);d=(np.maximum.accumulate(np.r_[0,c])[1:]-c).max()
    y=pnl.groupby(q.y).sum();return dict(n=len(q),wk=round(len(q)/yrs/52.18,1),bo=round(1-ok.mean(),3),rr=round(float((risk/cap*100).mean()),2),ry=round(pnl.sum()/yrs/cap*100,1),dd=round(d/cap*100,1),y26=round(float(y.get(2026,0))/cap*100,1),neg=int((y<0).sum()))
O={}
for lab,m in (('4 biểu đồ',K[1:5]),('USDJPY + NAS nhiễu',K[1:3]),('USDJPY, SP500, NAS ICT',[K[1],K[3],K[4]])):
    for cap in (2500,5000,10000):
        for rk in (.1,.15,.25): O[lab,cap,rk]=run(m,cap,rk);print(lab,cap,rk,O[lab,cap,rk])
pickle.dump(O,open(P_+'cap.pkl','wb'))

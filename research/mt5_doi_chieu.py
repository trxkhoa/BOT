import pandas as pd,numpy as np
D=pd.read_pickle('deals.pkl');O=pd.read_pickle('orders.pkl').set_index(1)
D=D[D.Symbol.notna()].reset_index(drop=True);T=[]
for k in range(0,len(D),2):
    a,b=D.iloc[k],D.iloc[k+1];assert a.Direction=='in' and b.Direction=='out'
    sl=float(O.loc[int(a.Order)][7]);d=1 if a.Type=='buy' else -1;v=float(a.Volume)
    e,x=float(a.Price),float(b.Price);rk=(e-sl)*d
    T.append(dict(tin=pd.Timestamp(a.Time.replace('.','-')),tout=pd.Timestamp(b.Time.replace('.','-')),d=d,v=v,e=e,sl=sl,x=x,rk=rk,R=(x-e)*d/rk,usd=float(b.Profit)+float(b.Swap),swap=float(b.Swap),how='SL' if str(b.Comment).startswith('sl') else 'khac'))
T=pd.DataFrame(T);T['ny']=T.tin.dt.tz_localize('UTC').dt.tz_convert('America/New_York').dt.tz_localize(None);T['nyx']=T.tout.dt.tz_localize('UTC').dt.tz_convert('America/New_York').dt.tz_localize(None);T['day']=T.ny.dt.normalize();T.to_pickle('T.pkl')
if __name__=='__main__':
    print(len(T),'R tong %.2f TB %.3f'%(T.R.sum(),T.R.mean()),'usd',T.usd.sum(),'risk usd TB',(T.rk*T.v).mean(),'SL diem',T.rk.describe().round(1).to_dict())
    print(T.groupby(T.ny.dt.month).agg(n=('R','size'),R=('R','sum'),usd=('usd','sum')).round(2).T.to_string())
    print(T.groupby(T.ny.dt.strftime('%H:%M')).R.agg(['size','mean','sum']).round(2).T.to_string());print(T.groupby('d').R.agg(['size','mean','sum']).round(2));print(T.groupby(T.ny.dt.dayofweek).R.agg(['size','mean','sum']).round(2))
    print(T.groupby('how').R.agg(['size','mean','sum']))
    late=T[(T.nyx.dt.normalize()!=T.day)|(T.nyx.dt.strftime('%H:%M')>'15:56')];print('giu qua phien');print(late[['ny','nyx','d','e','x','R','usd','swap']].to_string())
    S=pd.read_pickle('/home/claude/data/ea2/tr4.pkl');S=S[(S.model=='NAS100 vùng nhiễu')&(S.y==2026)].copy();S['day']=S.ny.dt.normalize()
    m=T.merge(S,on='day',how='outer',indicator=True,suffixes=('','_s'));m2=m[m.day<='2026-11-13'];print(m2._merge.value_counts().to_dict())
    b=m2[m2._merge=='both'];print('cung chieu',(b.d==b.dir).mean(),'cung gio',(b.ny==b.ny_s).mean(),'R mt5 %.2f mo phong %.2f'%(b.R.sum(),b.R_s.sum()),'tq',b.R.corr(b.R_s))
    print('chi MT5',m2[m2._merge=='left_only'].R.agg(['size','sum']).to_dict(),'chi MP',m2[m2._merge=='right_only'].R_s.agg(['size','sum']).to_dict())
    lo=m2[m2._merge=='right_only'];print(lo[['day','ny_s','dir','R_s','how_s']].to_string())

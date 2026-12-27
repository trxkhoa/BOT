import sys;sys.path.insert(0,'/home/claude/data/ea2')
from final9 import *
F10=(('xau',K9[0],'XAUUSD'),('jpy',K9[1],'USDJPY'),('nas',K9[2],'NAS100'),('pre',K9[3],'NAS100'),('nasict',K9[4],'NAS100'),('spxict',K9[5],'SP500'),('fx_uj',K9[6],'USDJPY'),('fx_ej',K9[7],'EURJPY'),('fx_gj',K9[8],'GBPJPY'),('smc_xau',K12[9],'XAUUSD'),('smc_nas',K12[10],'NAS100'),('smc_spx',K12[11],'SP500'))
if __name__=='__main__':
    R={}
    for f,n,s in F10:
        d=load('v53/'+f,n,s);d=d[d.kind=='THAT'].copy()
        if f.startswith('fx_'): d['ny']=pd.to_datetime(d.tin,format='%Y.%m.%d %H:%M').dt.tz_localize('UTC').dt.tz_convert('America/New_York').dt.tz_localize(None);d['y']=d.ny.dt.year;d['day']=(d.ny+pd.Timedelta(hours=6)).dt.normalize()
        R[n]=d
    allt=pd.concat(list(R.values()));allt.to_pickle(P_+'tr10.pkl');per=((2005,2009),(2010,2018),(2019,2022),(2023,2026));S={}
    for n,r in R.items():
        s=stat(r);s['p4']=[r[(r.y>=a)&(r.y<=b)].R.mean() for a,b in per];s['m2']=(r.R**2).mean();s['win2']=(r.R>0.02).mean();s['y26']=r[r.y==2026].R.sum();S[n]=s;print(f"{n:28s} n{s['n']} {s['avg']:+.3f} t{s['t']:.1f} thắng {s['win2']:.0%} DD {s['dd']:.0f}R chuỗi {s['st']} {s['ry']:.1f}R/năm năm âm {s['neg']}/{len(s['y'])} 2026 {s['y26']:.1f}")
    al=np.fromfile('/home/claude/data/ict/xau.bin',dtype=[('t','<i8'),('o','<f8'),('h','<f8'),('l','<f8'),('c','<f8'),('sid','<i4'),('mod','<i2'),('dow','<i2')]);sz=pd.Series(al['sid']).value_counts()
    days=pd.to_datetime(sz[sz>=300].index.sort_values(),unit='D');days=days[(days>='2010-12-15')&(days<='2026-10-09')&(days.dayofweek<5)];yrs=(days[-1]-days[0]).days/365.25;P={};DR={}
    PL={'Bản 5.30: 7 biểu đồ':K9[:7],'Bản 5.30: 9 biểu đồ':K9[:7]+K12[10:12],'Bản 5.30: 10 biểu đồ':K9[:7]+K12[9:12],'Bản 5.30: 12 biểu đồ':K12};old=pd.read_pickle(P_+'tr9.pkl')
    for tag,src in (('Bản 5.20',old),('Bản 5.30',allt)):
        for nm,L in PL.items():
            nm=nm.replace('Bản 5.30',tag);a=src[src.model.isin(L)];a=a[(a.day>='2010-12-15')&(a.day<='2026-10-09')];g=a.groupby('day').R.agg(['sum','size']);x=g['sum'].reindex(days.union(g.index)).fillna(0);n=g['size'].reindex(days).fillna(0);y=x.groupby(x.index.year).sum();mo=x.groupby(x.index.to_period('M')).sum();ao=a.sort_values('out')
            P[nm]=dict(n=len(a),wk=len(a)/yrs/52.18,cov=(n>0).mean(),ry=x.sum()/yrs,avg=a.R.mean(),win=(a.R>0.02).mean(),dd=dd(ao.R.values),st=streak(ao.R.values),worst=x.min(),t=x.mean()/x.std()*len(x)**.5,sh=x.mean()/x.std()*260**.5,neg=int((y<0).sum()),ny=len(y),mneg=(mo<0).mean(),r23=x[x.index>='2023-01-01'].sum()/((days[-1]-pd.Timestamp('2023-01-01')).days/365.25),y=y.to_dict(),y26=float(y.get(2026,0)));DR[nm]=x;print(nm,{q:(round(float(v),3)) for q,v in P[nm].items() if q!='y'})
    m=allt[allt.model.isin(K12)];c=m.pivot_table(index='day',columns='model',values='R',aggfunc='sum').corr(min_periods=60)[K12].loc[K12];print(c.round(2).to_string())
    pickle.dump(dict(S=S,P=P,DR=DR,corr=c),open(P_+'v10.pkl','wb'))

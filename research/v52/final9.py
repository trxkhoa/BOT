import sys;sys.path.insert(0,'/home/claude/data/ea2')
from final8 import *
SMN=(('smc_xau','Vàng SMC','XAUUSD'),('smc_nas','NAS100 SMC','NAS100'),('smc_spx','SP500 SMC (chỉ mua)','SP500'))
K12=K9+[n for _,n,_ in SMN]
PN9=('Bản 5.10: 7 biểu đồ','Bản 5.20: 9 biểu đồ (thêm SMC trên NAS100, SP500)','Bản 5.20: 10 biểu đồ (thêm cả SMC trên vàng)','Chỉ ba biểu đồ SMC')
if __name__=='__main__':
    T={n:load('v52/'+f,n,s) for f,n,s in SMN};R={n:t[t.kind=='THAT'].copy() for n,t in T.items()}
    old=pd.read_pickle(P_+'tr8.pkl');allt=pd.concat([old]+list(R.values()));allt.to_pickle(P_+'tr9.pkl')
    per=((2005,2009),(2010,2018),(2019,2022),(2023,2026));S={}
    g=R['Vàng SMC'];g['set']=g.id.str.extract(r'-SMC(\d)-')[0]
    for n,r in list(R.items())+[('Vàng SMC: thiết lập 2',g[g.set=='2']),('Vàng SMC: thiết lập 3',g[g.set=='3'])]:
        for lab,q in ((n,r),(n+' - mua',r[r.dir>0]),(n+' - bán',r[r.dir<0])):
            if len(q)<50: continue
            s=stat(q);s['p4']=[q[(q.y>=a)&(q.y<=b)].R.mean() for a,b in per];s['m2']=(q.R**2).mean();s['win2']=(q.R>0.02).mean();s['y26']=q[q.y==2026].R.sum();S[lab]=s;print(f"{lab:30s} n{s['n']} {s['yr']/52.18:.2f}/tuần {s['avg']:+.3f} t{s['t']:.1f} thắng {s['win2']:.0%} {[round(x,3) for x in s['p4']]} DD {s['dd']:.0f}R chuỗi {s['st']} {s['ry']:.1f}R/năm năm âm {s['neg']}/{len(s['y'])} 2026 {s['y26']:.1f}")
    al=np.fromfile('/home/claude/data/ict/xau.bin',dtype=[('t','<i8'),('o','<f8'),('h','<f8'),('l','<f8'),('c','<f8'),('sid','<i4'),('mod','<i2'),('dow','<i2')]);sz=pd.Series(al['sid']).value_counts()
    days=pd.to_datetime(sz[sz>=300].index.sort_values(),unit='D');days=days[(days>='2010-12-15')&(days<='2026-10-09')&(days.dayofweek<5)];yrs=(days[-1]-days[0]).days/365.25;P={};DR={}
    PL=dict(zip(PN9,(K9[:7],K9[:7]+K12[10:12],K9[:7]+K12[9:12],K12[9:12])));PL['12 biểu đồ (thêm EURJPY, GBPJPY)']=K12
    for nm,L in PL.items():
        a=allt[allt.model.isin(L)];a=a[(a.day>='2010-12-15')&(a.day<='2026-10-09')];g=a.groupby('day').R.agg(['sum','size']);x=g['sum'].reindex(days.union(g.index)).fillna(0);n=g['size'].reindex(days).fillna(0);y=x.groupby(x.index.year).sum();mo=x.groupby(x.index.to_period('M')).sum();ao=a.sort_values('out')
        P[nm]=dict(n=len(a),wk=len(a)/yrs/52.18,cov=(n>0).mean(),ry=x.sum()/yrs,avg=a.R.mean(),win=(a.R>0.02).mean(),dd=dd(ao.R.values),st=streak(ao.R.values),worst=x.min(),t=x.mean()/x.std()*len(x)**.5,sh=x.mean()/x.std()*260**.5,neg=int((y<0).sum()),ny=len(y),mneg=(mo<0).mean(),r23=x[x.index>='2023'].sum()/((days[-1]-pd.Timestamp('2023-01-01')).days/365.25),y=y.to_dict(),y26=float(y.get(2026,0)));DR[nm]=x;print(nm,{q:(round(float(v),3)) for q,v in P[nm].items() if q!='y'})
    m=allt[allt.model.isin(K12)];c=m.pivot_table(index='day',columns='model',values='R',aggfunc='sum').corr(min_periods=60)[K12].loc[K12];print(c.round(2).iloc[:,9:].to_string())
    pickle.dump(dict(S=S,P=P,DR=DR,corr=c),open(P_+'v9.pkl','wb'))

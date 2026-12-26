import sys;sys.path.insert(0,'/home/claude/data/ea2')
from final5 import *
K9=['Vàng phá vùng Á','USDJPY phá vùng Á','NAS100 vùng nhiễu','NAS100 trước giờ mở cửa','NAS100 ICT 10h','SP500 ICT 10h','USDJPY giờ chốt Tokyo','EURJPY giờ chốt Tokyo','GBPJPY giờ chốt Tokyo']
FXN=(('fx_uj',K9[6],'USDJPY'),('fx_ej',K9[7],'EURJPY'),('fx_gj',K9[8],'GBPJPY'))
PN8=('Bản 5.00: bộ 6 biểu đồ','Bản 5.10: 7 biểu đồ (thêm USDJPY giờ chốt)','Bản 5.10: 9 biểu đồ (đề xuất)','Chỉ ba biểu đồ giờ chốt Tokyo')
if __name__=='__main__':
    T={n:load('v51/'+f,n,s) for f,n,s in FXN};R={n:t[t.kind=='THAT'].copy() for n,t in T.items()}
    for n in R:   # mã phân tích ghi giờ Tokyo: tính lại giờ New York từ giờ vào lệnh
        d=R[n];d['ny']=pd.to_datetime(d.tin,format='%Y.%m.%d %H:%M').dt.tz_localize('UTC').dt.tz_convert('America/New_York').dt.tz_localize(None);d['y']=d.ny.dt.year;d['day']=(d.ny+pd.Timedelta(hours=6)).dt.normalize()
    old=pd.read_pickle(P_+'tr6.pkl');allt=pd.concat([old]+list(R.values()));allt.to_pickle(P_+'tr8.pkl')
    per=((2007,2009),(2010,2018),(2019,2022),(2023,2026));S={}
    for n,r in R.items():
        for lab,q in ((n,r),(n+' - mua',r[r.dir>0]),(n+' - bán',r[r.dir<0])):
            if len(q)<50: continue
            s=stat(q);s['p4']=[q[(q.y>=a)&(q.y<=b)].R.mean() for a,b in per];s['m2']=(q.R**2).mean();s['win2']=(q.R>0.02).mean();S[lab]=s;print(f"{lab:30s} n{s['n']} {s['yr']/52.18:.2f}/tuần {s['avg']:+.3f} t{s['t']:.1f} thắng {s['win2']:.0%} {[round(x,3) for x in s['p4']]} DD {s['dd']:.0f}R chuỗi {s['st']} {s['ry']:.1f}R/năm năm âm {s['neg']}/{len(s['y'])}")
    al=np.fromfile('/home/claude/data/ict/xau.bin',dtype=[('t','<i8'),('o','<f8'),('h','<f8'),('l','<f8'),('c','<f8'),('sid','<i4'),('mod','<i2'),('dow','<i2')]);sz=pd.Series(al['sid']).value_counts()
    days=pd.to_datetime(sz[sz>=300].index.sort_values(),unit='D');days=days[(days>='2010-12-15')&(days<='2026-10-09')&(days.dayofweek<5)];yrs=(days[-1]-days[0]).days/365.25;P={};DR={}
    PL=dict(zip(PN8,(K9[:6],K9[:7],K9,K9[6:])))
    for nm,L in PL.items():
        a=allt[allt.model.isin(L)];a=a[(a.day>='2010-12-15')&(a.day<='2026-10-09')];g=a.groupby('day').R.agg(['sum','size']);x=g['sum'].reindex(days.union(g.index)).fillna(0);n=g['size'].reindex(days).fillna(0);y=x.groupby(x.index.year).sum();mo=x.groupby(x.index.to_period('M')).sum();ao=a.sort_values('out')
        P[nm]=dict(n=len(a),wk=len(a)/yrs/52.18,cov=(n>0).mean(),ry=x.sum()/yrs,avg=a.R.mean(),win=(a.R>0.02).mean(),dd=dd(ao.R.values),st=streak(ao.R.values),worst=x.min(),t=x.mean()/x.std()*len(x)**.5,sh=x.mean()/x.std()*260**.5,neg=int((y<0).sum()),ny=len(y),mneg=(mo<0).mean(),y=y.to_dict(),y26=float(y.get(2026,0)));DR[nm]=x;print(nm,{q:(round(float(v),3)) for q,v in P[nm].items() if q!='y'})
    m=allt[allt.model.isin(K9)];c=m.pivot_table(index='day',columns='model',values='R',aggfunc='sum').corr()[K9].loc[K9];print(c.round(2).to_string())
    pickle.dump(dict(S=S,P=P,DR=DR,corr=c),open(P_+'v8.pkl','wb'))

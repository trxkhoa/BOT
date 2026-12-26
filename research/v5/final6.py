import sys;sys.path.insert(0,'/home/claude/data/ea2')
from final5 import *
NM6=(('xau','Vàng phá vùng Á','XAUUSD'),('jpy','USDJPY phá vùng Á','USDJPY'),('nas','NAS100 vùng nhiễu','NAS100'),('pre','NAS100 trước giờ mở cửa','NAS100'),('nasict','NAS100 ICT 10h','NAS100'),('spxict','SP500 ICT 10h','SP500'),('crt','NAS100 CRT+ABS (chạy ảo)','NAS100'))
PN=('Bản 4.10: bộ 5 biểu đồ','Bản 5.00: bộ 6 biểu đồ (đề xuất)','Bản 5.00: 5 biểu đồ, không vàng (vốn nhỏ)','Bản 5.00: 4 biểu đồ bạn vừa chạy','Bản 5.00: chỉ NAS100 trước giờ mở cửa')
if __name__=='__main__':
    T={n:load('v50/'+f,n,s) for f,n,s in NM6};R={n:t[t.kind=='THAT'] for n,t in T.items()};S={n:stat(r) for n,r in R.items()};k=[n for _,n,_ in NM6]
    for n in k: s=S[n];print(f"{n:28s} n{s['n']:5d} {s['yr']/52.18:.1f}/tuần TB {s['avg']:+.3f} t{s['t']:.1f} thắng {s['win']:.0%} kỳ {[round(x,3) for x in s['p']]} DD {s['dd']:.0f} chuỗi {s['st']} {s['ry']:.1f}R/năm")
    al=np.fromfile('/home/claude/data/ict/xau.bin',dtype=[('t','<i8'),('o','<f8'),('h','<f8'),('l','<f8'),('c','<f8'),('sid','<i4'),('mod','<i2'),('dow','<i2')]);sz=pd.Series(al['sid']).value_counts()
    days=pd.to_datetime(sz[sz>=300].index.sort_values(),unit='D');days=days[(days>='2010-12-15')&(days<='2026-11-13')&(days.dayofweek<5)];yrs=(days[-1]-days[0]).days/365.25
    PL=dict(zip(PN,([k[0],k[1],k[2],k[4],k[5]],k[:6],k[1:6],[k[0],k[1],k[2],k[5]],[k[3]])));P={};DR={}
    for nm,L in PL.items():
        a=pd.concat([R[x] for x in L]);a=a[a.day>='2010-12-15'];g=a.groupby('day').R.agg(['sum','size']);x=g['sum'].reindex(days.union(g.index)).fillna(0);n=g['size'].reindex(days).fillna(0);y=x.groupby(x.index.year).sum();mo=x.groupby(x.index.to_period('M')).sum();ao=a.sort_values('out')
        P[nm]=dict(n=len(a),wk=len(a)/yrs/52.18,cov=(n>0).mean(),ry=x.sum()/yrs,avg=a.R.mean(),win=(a.R>0.02).mean(),dd=dd(ao.R.values),st=streak(ao.R.values),worst=x.min(),t=x.mean()/x.std()*len(x)**.5,neg=int((y<0).sum()),ny=len(y),mneg=(mo<0).mean(),y=y.to_dict(),y26=float(y.get(2026,0)),r23=x[x.index>='2023'].sum()/((days[-1]-pd.Timestamp('2023-01-01')).days/365.25));DR[nm]=x
        print(nm,{q:(round(float(v),3)) for q,v in P[nm].items() if q!='y'})
    c=pd.DataFrame({n:R[n].groupby('day').R.sum() for n in k}).corr();print(c.round(2).to_string())
    tr=pd.concat([R[x] for x in k]);tr.to_pickle(P_+'tr6.pkl')
    wide=T[k[3]];wide=wide[(wide.kind=='AO')&wide.why.str.contains('quá rộng')];print('bị bỏ vì vùng rộng',stat(wide)['n'],round(wide.R.mean(),3))
    V=pickle.load(open(P_+'v5.pkl','rb'));V.update(S6=S,P6=P,DR6=DR,corr6=c,wide=stat(wide));pickle.dump(V,open(P_+'v6.pkl','wb'))

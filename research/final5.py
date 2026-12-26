import sys;sys.path.insert(0,'/home/claude/data/ea2')
from par import *
import pickle
from final3 import dd,streak,tday
P_='/home/claude/data/ea2/'
NM=(('w_xau','Vàng phá vùng Á','XAUUSD'),('w_jpy','USDJPY phá vùng Á','USDJPY'),('w_nas','NAS100 vùng nhiễu','NAS100'),('w_nasict','NAS100 ICT 10h','NAS100'),('w_spxict','SP500 ICT 10h','SP500'),('w_crt','NAS100 CRT+ABS (chạy ảo)','NAS100'))
def load(f,n,s):
    d=ea(P_+f+'.csv');d['model']=n;d['sym']=s;d['day']=(d.ny+pd.Timedelta(hours=6)).dt.normalize();d['out']=pd.to_datetime(d.tout,format='%Y.%m.%d %H:%M');return d
def stat(r):
    r=r.sort_values('ny');yr=(r.ny.max()-r.ny.min()).days/365.25;y=r.groupby('y').R.sum()
    return dict(n=len(r),yr=len(r)/yr,avg=r.R.mean(),t=tday(r),win=(r.R>0).mean(),p=[r[(r.y>=a)&(r.y<=b)].R.mean() for a,b in ((2010,2018),(2019,2022),(2023,2026))],dd=dd(r.R.values),st=streak(r.R.values),ry=r.R.sum()/yr,y=y.to_dict(),neg=int((y<0).sum()))
if __name__=='__main__':
    L5=lambda f,t,n,m:load('v41/'+f[2:]+'_'+t,n,m)
    T={(n,t):L5(f,t,n,s) for t in ('0','05','1') for f,n,s in NM};S={}
    for f,n,s in NM:
        for t in ('0','05','1'): S[n,t]=stat(T[n,t][T[n,t].kind=='THAT'])
        print(n,[round(S[n,t]['avg'],3) for t in ('0','05','1')])
    O={n:(lambda d:d[d.kind=='THAT'])(load(f+'_05',n,s)) for f,n,s in NM}
    o=O['Vàng phá vùng Á'].iloc[:0];z=pd.read_pickle(P_+'tr4.pkl');goldskip=z[z.model=='Vàng bị lọc vì ngược D1 (ảo)']
    nzskip=T['NAS100 vùng nhiễu','05'];nzskip=nzskip[(nzskip.kind=='AO')&nzskip.why.str.contains('khoảng trống')].copy();nzskip['model']='NAS100 bị lọc vì ngược khoảng trống (ảo)'
    al=np.fromfile('/home/claude/data/ict/xau.bin',dtype=[('t','<i8'),('o','<f8'),('h','<f8'),('l','<f8'),('c','<f8'),('sid','<i4'),('mod','<i2'),('dow','<i2')]);sz=pd.Series(al['sid']).value_counts()
    days=pd.to_datetime(sz[sz>=300].index.sort_values(),unit='D');days=days[(days>='2010-12-15')&(days<='2026-11-13')&(days.dayofweek<5)];yrs=(days[-1]-days[0]).days/365.25
    R={n:T[n,'05'][T[n,'05'].kind=='THAT'] for _,n,_ in NM};k=[n for _,n,_ in NM];oldg=pd.concat([O[k[0]],goldskip])
    PL={'Bản 2.00: chỉ ICT 10h':[O[k[3]],O[k[4]]],'Bản 3.00: bộ 4 biểu đồ':[oldg,O[k[2]],O[k[3]],O[k[4]]],'Bản 4.00: bộ 5 biểu đồ':[O[x] for x in k[:5]],'Bản 4.10: bộ 5 biểu đồ (đề xuất)':[R[x] for x in k[:5]],'Bản 4.10: 4 biểu đồ, không vàng (vốn nhỏ)':[R[x] for x in k[1:5]],'Bản 4.00: 4 biểu đồ, không vàng':[O[x] for x in k[1:5]],'Bản 4.10: chỉ NAS100 vùng nhiễu':[R[k[2]]],'Bản 4.10: USDJPY và NAS100 vùng nhiễu':[R[k[1]],R[k[2]]],'Bản 4.10: bộ 5 cộng CRT+ABS nếu bật lệnh thật':[R[x] for x in k]}
    P={};DR={}
    for nm,L in PL.items():
        a=pd.concat(L);a=a[a.day>='2010-12-15'];g=a.groupby('day').R.agg(['sum','size']);x=g['sum'].reindex(days.union(g.index)).fillna(0);n=g['size'].reindex(days).fillna(0);y=x.groupby(x.index.year).sum();mo=x.groupby(x.index.to_period('M')).sum();ao=a.sort_values('out')
        P[nm]=dict(n=len(a),wk=len(a)/yrs/52.18,cov=(n>0).mean(),ry=x.sum()/yrs,avg=a.R.mean(),win=(a.R>0.02).mean(),dd=dd(ao.R.values),st=streak(ao.R.values),worst=x.min(),t=x.mean()/x.std()*len(x)**.5,neg=int((y<0).sum()),ny=len(y),mneg=(mo<0).mean(),y=y.to_dict(),y26=float(y.get(2026,0)),r23=x[x.index>='2023'].sum()/((days[-1]-pd.Timestamp('2023-01-01')).days/365.25));DR[nm]=x
        print(nm,{q:(round(float(v),3)) for q,v in P[nm].items() if q!='y'})
    from mc3 import sim
    from tabs3x import one
    MC={};BC={}
    for nm in ('Bản 4.10: bộ 5 biểu đồ (đề xuất)','Bản 4.10: 4 biểu đồ, không vàng (vốn nhỏ)'):
        for shr in (1,.5,0):
            for rk in (.1,.15,.25,.35): MC[nm,shr,rk]=sim(DR[nm],shr,rk)
            for rk in (.1,.15,.25): BC[nm,shr,rk]=one(DR[nm],shr,rk,6,5)
            print(nm[:40],shr,{rk:(round(MC[nm,shr,rk]['p'],2),round(MC[nm,shr,rk]['f'],2),MC[nm,shr,rk]['m'] and round(MC[nm,shr,rk]['m'])) for rk in (.1,.15,.25,.35)},'BC',{rk:round(BC[nm,shr,rk][0],2) for rk in (.1,.15,.25)})
    tr=pd.concat([R[x] for x in k]+[goldskip,nzskip]);tr.to_pickle(P_+'tr5.pkl')
    c=pd.DataFrame({n:R[n].groupby('day').R.sum() for n in k}).corr();print(c.round(2).to_string())
    V=pickle.load(open(P_+'v4.pkl','rb'));V.update(S5=S,P5=P,DR5=DR,MC5=MC,BC5=BC,corr5=c,nzskip=stat(nzskip));pickle.dump(V,open(P_+'v5.pkl','wb'))

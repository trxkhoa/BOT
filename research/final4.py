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
    T={(n,t):load(f'{f}_{t}',n,s) for t in ('0','05','1') for f,n,s in NM};S={}
    for f,n,s in NM:
        for t in ('0','05','1'): S[n,t]=stat(T[n,t][T[n,t].kind=='THAT']);print(n,t,{k:(round(v,3) if isinstance(v,float) else [round(z,3) for z in v] if k=='p' else v) for k,v in S[n,t].items() if k!='y'})
    sk=T['Vàng phá vùng Á','05'];sk=sk[sk.kind=='AO'].copy();print('vàng bị lọc (ảo, chưa trượt giá)',len(sk),sk.R.mean());old=ea(P_+'v3out/r_xau_05.csv');old=old[old.kind=='THAT'];o=old[old.id.isin(sk.id)].copy();o['model']='Vàng bị lọc vì ngược D1 (ảo)';o['sym']='XAUUSD';o['day']=(o.ny+pd.Timedelta(hours=6)).dt.normalize();o['out']=pd.to_datetime(o.tout,format='%Y.%m.%d %H:%M');print('cùng lệnh có trượt giá',len(o),stat(o))
    cv=load('w_crtv','x','x');cv=cv[cv.kind=='THAT'];print('CRT+ABS Oanda KL thật',{k:v for k,v in stat(cv).items() if k!='y'},cv[cv.y<=2009].R.agg(['size','mean']).to_dict())
    al=np.fromfile('/home/claude/data/ict/xau.bin',dtype=[('t','<i8'),('o','<f8'),('h','<f8'),('l','<f8'),('c','<f8'),('sid','<i4'),('mod','<i2'),('dow','<i2')]);sz=pd.Series(al['sid']).value_counts()
    days=pd.to_datetime(sz[sz>=300].index.sort_values(),unit='D');days=days[(days>='2010-12-15')&(days<='2026-11-13')&(days.dayofweek<5)];yrs=(days[-1]-days[0]).days/365.25
    R={n:T[n,'05'][T[n,'05'].kind=='THAT'] for _,n,_ in NM};k=[n for _,n,_ in NM];oldg=pd.concat([R[k[0]],o])
    PL={'Bản 2.00: chỉ ICT 10h':[R[k[3]],R[k[4]]],'Bản 3.00: bộ 4 biểu đồ, chưa lọc':[oldg,R[k[2]],R[k[3]],R[k[4]]],'Chỉ vàng, có lọc D1':[R[k[0]]],'Bộ 4 biểu đồ, có lọc, không USDJPY':[R[k[0]],R[k[2]],R[k[3]],R[k[4]]],'Bộ 5 biểu đồ, có lọc (đề xuất)':[R[x] for x in k[:5]],'Bộ 5 cộng CRT+ABS nếu bật lệnh thật':[R[x] for x in k],'Vốn nhỏ: USDJPY, NAS100, SP500 (không vàng)':[R[x] for x in k[1:5]]}
    P={};DR={}
    for nm,L in PL.items():
        a=pd.concat(L);a=a[a.day>='2010-12-15'];g=a.groupby('day').R.agg(['sum','size']);x=g['sum'].reindex(days.union(g.index)).fillna(0);n=g['size'].reindex(days).fillna(0);wk=n.groupby(n.index.to_period('W')).sum();y=x.groupby(x.index.year).sum();mo=x.groupby(x.index.to_period('M')).sum();ao=a.sort_values('out');rec=n[n.index>='2023']
        P[nm]=dict(n=len(a),wk=len(a)/yrs/52.18,cov=(n>0).mean(),cov23=(rec>0).mean(),ry=x.sum()/yrs,avg=a.R.mean(),dd=dd(ao.R.values),st=streak(ao.R.values),worst=x.min(),t=x.mean()/x.std()*len(x)**.5,neg=int((y<0).sum()),ny=len(y),mneg=(mo<0).mean(),y=y.to_dict(),r23=x[x.index>='2023'].sum()/((days[-1]-pd.Timestamp('2023-01-01')).days/365.25));DR[nm]=x
        print(nm,{q:(round(float(v),3)) for q,v in P[nm].items() if q!='y'})
    V=pickle.load(open(P_+'v3.pkl','rb'))
    from mc3 import sim
    from tabs3x import one
    MC={};BC={}
    for nm in ('Bộ 5 biểu đồ, có lọc (đề xuất)','Vốn nhỏ: USDJPY, NAS100, SP500 (không vàng)'):
        for shr in (1,.5,0):
            for rk in (.1,.15,.25,.35): MC[nm,shr,rk]=sim(DR[nm],shr,rk)
            for rk in (.1,.15,.25): BC[nm,shr,rk]=one(DR[nm],shr,rk,6,5)
            print(nm[:12],shr,{rk:(round(MC[nm,shr,rk]['p'],2),round(MC[nm,shr,rk]['f'],2),MC[nm,shr,rk]['m'] and round(MC[nm,shr,rk]['m'])) for rk in (.1,.15,.25,.35)},'BC',{rk:round(BC[nm,shr,rk][0],2) for rk in (.1,.15,.25)})
    tr=pd.concat([R[x] for x in k]+[o]);tr.to_pickle(P_+'tr4.pkl')
    c=pd.DataFrame({n:R[n].groupby('day').R.sum() for n in k}).corr();print(c.round(2).to_string())
    V.update(S4=S,P4=P,DR4=DR,MC4=MC,BC4=BC,corr4=c,crtv=stat(cv),crtv09=(int((cv.y<=2009).sum()),float(cv[cv.y<=2009].R.mean())),skip=stat(o));pickle.dump(V,open(P_+'v4.pkl','wb'))

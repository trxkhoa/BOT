import sys;sys.path.insert(0,'/home/claude/data/ea2')
from par import *
import pickle
NM=(('r_xau','Vàng phá vùng Á','XAUUSD'),('r_jpy','USDJPY phá vùng Á','USDJPY'),('r_nas','NAS100 vùng nhiễu','NAS100'),('r_nasict','NAS100 ICT 10h','NAS100'),('r_spxict','SP500 ICT 10h','SP500'))
def dd(x): e=np.r_[0,np.cumsum(x)];return float((np.maximum.accumulate(e)-e).max())
def streak(x):
    m=c=0
    for v in x: c=c+1 if v<0 else 0;m=max(m,c)
    return m
def tday(x):
    g=x.groupby('day').R.sum();return g.mean()/g.std()*len(g)**.5
if __name__=='__main__':
  T={}
  for t in ('0','05','1'):
      for f,n,s in NM:
          d=ea(f'/home/claude/data/ea2/{f}_{t}.csv');d['model']=n;d['sym']=s;d['day']=(d.ny+pd.Timedelta(hours=6)).dt.normalize();d['out']=pd.to_datetime(d.tout,format='%Y.%m.%d %H:%M');T[n,t]=d
  S={}
  for n in [x[1] for x in NM]:
      for t in ('0','05','1'):
          d=T[n,t];r=d[d.kind=='THAT'].sort_values('ny');yr=(r.ny.max()-r.ny.min()).days/365.25
          p=[r[(r.y>=a)&(r.y<=b)].R.mean() for a,b in ((2010,2018),(2019,2022),(2023,2026))];y=r.groupby('y').R.sum()
          S[n,t]=dict(n=len(r),yr=len(r)/yr,avg=r.R.mean(),t=tday(r),win=(r.R>0).mean(),p=p,dd=dd(r.R.values),st=streak(r.R.values),ry=r.R.sum()/yr,y=y.to_dict(),neg=int((y<0).sum()),avgw=r.R[r.R>0].mean(),avgl=r.R[r.R<0].mean(),hold=((r.out-pd.to_datetime(r.tin,format='%Y.%m.%d %H:%M')).dt.total_seconds()/3600).median())
          print(n,t,{k:(round(v,3) if isinstance(v,float) else [round(z,3) for z in v] if k=='p' else v) for k,v in S[n,t].items() if k!='y'})
      d=T[n,'05'];r=d[d.kind=='THAT'];print('   cách thoát',r.groupby('how').R.agg(['size','mean']).round(2).T.to_dict())
  al=np.fromfile('/home/claude/data/ict/xau.bin',dtype=[('t','<i8'),('o','<f8'),('h','<f8'),('l','<f8'),('c','<f8'),('sid','<i4'),('mod','<i2'),('dow','<i2')]);sz=pd.Series(al['sid']).value_counts()
  days=pd.to_datetime(sz[sz>=300].index.sort_values(),unit='D');days=days[(days>='2010-12-15')&(days<='2026-11-13')&(days.dayofweek<5)]
  PL=(('Cũ (bản 2): ICT 10h trên NAS100 và SP500',(3,4)),('Chỉ vàng phá vùng Á',(0,)),('Vàng + NAS100 vùng nhiễu',(0,2)),('Bộ 4 biểu đồ (đề xuất)',(0,2,3,4)),('Bộ 5 biểu đồ, thêm USDJPY',(0,1,2,3,4)))
  P={};DR={}
  for nm,ix in PL:
      a=pd.concat([T[NM[i][1],'05'] for i in ix]);a=a[(a.kind=='THAT')&(a.day>='2010-12-15')];g=a.groupby('day').R.agg(['sum','size']);x=g['sum'].reindex(days.union(g.index)).fillna(0);n=g['size'].reindex(days).fillna(0);yrs=(days[-1]-days[0]).days/365.25
      wk=n.groupby(n.index.to_period('W')).sum();y=x.groupby(x.index.year).sum();mo=x.groupby(x.index.to_period('M')).sum();rec=n[n.index>='2023'];ao=a.sort_values('out')
      P[nm]=dict(n=len(a),wk=len(a)/yrs/52.18,cov=(n>0).mean(),cov23=(rec>0).mean(),w5=(wk>=5).mean(),w1=(wk>=1).mean(),ry=x.sum()/yrs,avg=a.R.mean(),dd=dd(ao.R.values),st=streak(ao.R.values),worst=x.min(),t=x.mean()/x.std()*len(x)**.5,neg=int((y<0).sum()),ny=len(y),mneg=(mo<0).mean(),y=y.to_dict(),r23=x[x.index>='2023'].sum()/((days[-1]-pd.Timestamp('2023-01-01')).days/365.25),dd23=dd(ao[ao.day>='2023'].R.values));DR[nm]=x
      print(nm,{k:(round(v,3) if isinstance(v,float) else v) for k,v in P[nm].items() if k!='y'},[round(v) for v in y])
  c=pd.DataFrame({n:T[n,'05'][T[n,'05'].kind=='THAT'].groupby('day').R.sum() for _,n,_ in NM});print(c.corr().round(2).to_string())
  pickle.dump(dict(S=S,P=P,DR=DR,corr=c.corr()),open('/home/claude/data/ea2/v3.pkl','wb'));pd.concat([T[n,'05'] for _,n,_ in NM]).to_pickle('/home/claude/data/ea2/tr3.pkl')

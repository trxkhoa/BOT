from kelport11 import *
import subprocess
q=a[a.tin>='2010-01-01'].copy();ep=lambda s:((s-pd.Timestamp('1970-01-01'))/pd.Timedelta(seconds=1)).values.astype(float)
dk=lambda s:(((s.dt.tz_localize('UTC').dt.tz_convert('America/New_York').dt.tz_localize(None)+pd.Timedelta(hours=7)).dt.normalize()-pd.Timestamp('1970-01-01')).dt.days).values.astype(float)
np.c_[ep(q.tin),ep(q.out),dk(q.tin),dk(q.out),q.model.map({m:i for i,m in enumerate(K)}).values.astype(float),q.R.values,q.mae.clip(-1.1,0).values,q.usd1.values,q.mn.values].astype(np.float64).tofile(f'px/prop11_{MODE}.bin')
T=np.fromfile(f'px/prop11_{MODE}.bin').reshape(-1,9);T=T[T[:,0]>=1292371200];rng=np.random.default_rng(11);D=86400.;t0=np.floor((T[:,0].min()/D-4)/7)*7*D+4*D+7*D
B=28;n=int((T[:,0].max()-t0)//(B*D))-1;blk=[]
for k in range(n*4):
    x0=t0+k*7*D;m=(T[:,0]>=x0-6*3600)&(T[:,0]<x0+B*D-6*3600);x=T[m].copy();x[:,0]-=x0;x[:,1]-=x0;x[:,2]-=x0/D;x[:,3]-=x0/D;blk.append(x)
out=[];N=int(1500*365/28)
for j in range(N):
    x=blk[rng.integers(len(blk))].copy();s=t0+j*B*D;x[:,0]+=s;x[:,1]+=s;x[:,2]+=s/D;x[:,3]+=s/D;out.append(x)
O_=np.concatenate(out);O_[:,1]=np.maximum(O_[:,1],O_[:,0]+1);O_.astype(float).tofile(f'px/boot11_{MODE}.bin');b0,b1=t0,t0+N*B*D
def rep(d,steps=2):
    ps=d.steps_ok>=steps;pay=d.t_pay>0;return dict(ps=ps.mean(),fail=d.fail.mean(),stuck=((~ps)&(d.fail==0)).mean(),tp=d.t_fund[ps].median()/30.4,ty=d.t_pay[pay].median()/30.4,ty90=d.t_pay[pay].quantile(.9)/30.4,ff=d.fund_fail[ps].mean(),paid=d.paid[ps].median(),wd=d.worstday.min())
def bs(**kw):
    f=f'px/b11_{MODE}.csv';subprocess.run(['./propX11',f'px/boot11_{MODE}.bin',f]+[f'{k}={v}' for k,v in {'s0':b0,'s1':b1-4*365*86400,'ds':140,**{f'mu{i}':PM[MODE][i][0] for i in range(12)},**{f'mm{i}':PM[MODE][i][1] for i in range(12)},**kw}.items()],check=True);return rep(pd.read_csv(f))
if __name__=='__main__':
    R_={}
    for ed in (1.,.5):
        for bal in (10000,2500):
            for nm,m in (('10',127+512+1024+2048),('12',4095)):
                for lab,kw in (('Kelly 1',dict(par=1.)),('Kelly 1,5',dict(par=1.5))):
                    z=bs(edge=ed,bal=bal,mask=m,**kw);R_[ed,bal,nm,lab]=z;print(ed,bal,nm,'biểu đồ',f'{lab:16s}',' '.join(f'{k} {v:.2f}' for k,v in z.items()))
    pickle.dump(R_,open(f'prop11_{MODE}.pkl','wb'))

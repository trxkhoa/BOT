import subprocess,pandas as pd,numpy as np,os,hashlib
from concurrent.futures import ThreadPoolExecutor
SY=('nas','spx','xau')
def one(sym,p):
    k=hashlib.md5((sym+str(sorted(p.items()))).encode()).hexdigest()[:12];f=f'/tmp/r_{k}.pkl'
    if os.path.exists(f): return pd.read_pickle(f)
    o=f'/tmp/r_{k}.csv';subprocess.run(['./ict',sym+'.bin','out='+o]+[f'{a}={b}' for a,b in p.items()],check=True)
    d=pd.read_csv(o);os.remove(o);d['dt']=pd.to_datetime(d.t,unit='s');d['y']=d.dt.dt.year;d['sym']=sym;d.to_pickle(f);return d
def many(cs,syms=SY):
    J=[(s,k) for k in cs for s in syms]
    with ThreadPoolExecutor(2) as ex: R=list(ex.map(lambda j:one(j[0],cs[j[1]]),J))
    out={}
    for (s,k),r in zip(J,R): out.setdefault(k,[]).append(r)
    return {k:pd.concat(v,ignore_index=True) for k,v in out.items()}
def st(d,c='r2'):
    n=len(d)
    if n<20: return n,np.nan,np.nan
    x=d[c].values;m=x.mean();g=(d[c]-m).groupby([d.sym,d.sid]).sum() if 'sym' in d else pd.Series(x-m)
    return n,m,m/(np.sqrt((g**2).sum())/n)
def sp(d,c='r2'):
    r=''
    for a,b in ((2010,2018),(2019,2022),(2023,2026)):
        n,m,t=st(d[(d.y>=a)&(d.y<=b)],c);r+=f'{n:6d} {m:+.3f} t{t:+.1f} |'
    return r

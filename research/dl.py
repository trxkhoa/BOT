from s3 import *
def D1(sym,**p):
    k=hashlib.md5(('d'+sym+str(sorted(p.items()))).encode()).hexdigest()[:12];f=f'/tmp/d_{k}.pkl'
    if os.path.exists(f): return pd.read_pickle(f)
    o=f'/tmp/d_{k}.csv';subprocess.run(['./dly',sym+'.bin','out='+o]+[f'{a}={b}' for a,b in p.items()],check=True);d=pd.read_csv(o);os.remove(o);d['y']=pd.to_datetime(d.t,unit='s').dt.year;d['sym']=sym;d.to_pickle(f);return d
C=dict(nas=.5,spx=.7,xau=.5)

from dl import *
def CR(sym,**p):
    k=hashlib.md5(('c2'+sym+str(sorted(p.items()))).encode()).hexdigest()[:12];f=f'/tmp/c_{k}.pkl'
    if os.path.exists(f): return pd.read_pickle(f)
    o=f'/tmp/c_{k}.csv';subprocess.run(['./crt',sym+'.bin','out='+o]+[f'{a}={b}' for a,b in p.items()],check=True);d=pd.read_csv(o);os.remove(o);d['y']=pd.to_datetime(d.t,unit='s').dt.year;d['sym']=sym;d.to_pickle(f);return d
BP=dict(nas=.5,spx=.7,xau=.5,jpy=.7,vxau=.5,vnas=1,vspx=1,vrut=1.5,vfnq=.5,vfes=.7,v5xau=.5,v1xau=.5,eur=.7,gbp=.8)
PER=((2005,2009),(2010,2018),(2019,2022),(2023,2026))
def F(d,c='r2'):
    d=d[d[c].notna()]
    return ' '.join(('%+.3f'%x[c].mean()+f'({len(x)})') if len(x)>=30 else '   -   ' for x in (d[(d.y>=a)&(d.y<=b)] for a,b in PER))+' | %+.3f t%+.1f'%st(d,c)[1:]

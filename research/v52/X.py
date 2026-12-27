from L import *
P4=((2005,2009),(2010,2018),(2019,2022),(2023,2026))
BP.update(dict(dax=.7,cac=1.,fts=1.,nik=1.2,vrut=1.5,xag=1.5,wti=2.,rn13=.5,rn14=.5,uj=.7,gu=.8,ej=.8,gj=1.,uc=1.2,au=1.2))
DEF={1:(5,3,1080,570),2:(15,3,0,900),3:(15,3,360,660)}
def X(s,st_,tf=None,sw=None,t0=None,t1=None,bp=None,slip=.5,be=3.,mr=.05):
    D=DEF[st_];tf=tf or D[0];sw=sw or D[1];t0=D[2] if t0 is None else t0;t1=D[3] if t1 is None else t1;bp=BP[s] if bp is None else bp
    o=f'/tmp/x_{os.getpid()}.csv';subprocess.run(['./smcx',f'../ict/{s}.bin',o]+[str(q) for q in (st_,tf,sw,bp,slip,t0,t1,be,mr)],check=True);d=pd.read_csv(o);os.remove(o);d['y']=pd.to_datetime(d.t,unit='s').dt.year;d['set']=st_;d['sym']=s
    # moi phien mot lenh (ca hai chieu)
    d=d.sort_values('t',kind='stable');return d[~d.sid.duplicated()].reset_index(drop=True)
def ln(d):
    n,m,t=st(d.R.values,d.sid.values);s=f'{n:5d} {m:+.3f} t{t:+4.1f} |'
    for a,b in P4: z=d[(d.y>=a)&(d.y<=b)].R;s+=f'{len(z):5d} {z.mean() if len(z)>=15 else np.nan:+.3f}|'
    return s+f' win {(d.R>.02).mean():.0%} m2 {(d.R**2).mean():.1f}'

import numpy as np,pandas as pd,subprocess,os,itertools
from concurrent.futures import ThreadPoolExecutor
F=['dir','mode','typ','swp','fvg','pos','disp','leg','t60','t240','tD','rbp','radr','age','r1','r2','r3','r5','rE','rL','rrL','mfe','eq','big','b1','b15','b2','b3']
RT=np.dtype([('t','<i8'),('te','<i8'),('sid','<i4'),('mod','<i2'),('dow','<i2')]+[(k,'<f4') for k in F])
BP=dict(xau=.5,vxau=.5,nas=.5,vnas=.5,spx=.7,vspx=.7,eu=.8,rxau=.5,rnas=.5,rn11=.5,rn12=.5,neu0=.8,neu1=.8,rspx=.7,vrut=1.5,dax=.7,uj=.7,xag=1.5)
def run(s,tf,sw,bp=None,slip=.5,wait=None,ltf=None,hold=0,obm=0):
    bp=BP[s] if bp is None else bp;wait=wait or {4:120,6:96,7:96,8:96,10:96,12:96,20:64,1:120,2:120,3:120,5:96,15:96,30:48,60:48,240:30}[tf];ltf=ltf or {4:1,6:1,7:1,8:1,10:1,12:1,20:3,1:1,2:1,3:1,5:1,15:1,30:3,60:3,240:15}[tf]
    o=f'/tmp/s_{s}_{tf}_{sw}_{bp}_{slip}_{wait}_{ltf}_{hold}_{obm}.bin'
    if not os.path.exists(o): subprocess.run(['./smc',f'../ict/{s}.bin',o+'x']+[str(x) for x in (tf,sw,bp,slip,wait,ltf,hold,obm)],check=True);os.rename(o+'x',o)
    a=np.fromfile(o,dtype=RT);d=pd.DataFrame(a);d['y']=pd.to_datetime(d.t,unit='s').dt.year;d['sym']=s
    d['h']=d['mod']//60;return d
def st(x,sid):
    n=len(x)
    if n<30: return n,np.nan,np.nan
    m=x.mean();u,i=np.unique(sid,return_inverse=True);g=np.bincount(i,x-m);return n,m,m/(np.sqrt((g**2).sum())/n+1e-12)
PER=((2005,2009),(2010,2018),(2019,2022),(2023,2026))
def line(d,c='r2'):
    n,m,t=st(d[c].values,d.sid.values);s=f'{n:6d} {m:+.3f} t{t:+5.1f} |'
    for a,b in PER[1:]:
        z=d[(d.y>=a)&(d.y<=b)];n,m,t=st(z[c].values,z.sid.values);s+=f'{n:6d} {m:+.3f} t{t:+4.1f} |'
    return s

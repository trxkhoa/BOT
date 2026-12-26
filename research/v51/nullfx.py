import numpy as np,sys
from fxload import T,O
rng=np.random.default_rng(7)
for s in ('uj','eu','gj'):
    a=np.fromfile(O+s+'.bin',dtype=T);n=len(a);pc=np.r_[a['o'][0],a['c'][:-1]]
    for k in range(2):
        g=np.where(rng.random(n)<.5,1,-1);go=np.log(a['o']/pc)*np.where(rng.random(n)<.5,1,-1);rc=np.log(a['c']/a['o'])*g;hi=np.log(a['h']/a['o']);lo=np.log(a['l']/a['o']);H=np.where(g>0,hi,-lo);L=np.where(g>0,lo,-hi)
        step=go+rc;cl=np.cumsum(step)+np.log(1000);op=cl-rc;b=a.copy();b['o']=np.exp(op);b['c']=np.exp(cl);b['h']=np.exp(op+H);b['l']=np.exp(op+L);b.tofile(f'{O}n{s}{k}.bin');print(s,k,b['c'][-1])

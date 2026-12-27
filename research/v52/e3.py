from c1 import *
from e2 import alpha
import ctx,glob
def sel(s,tf,sw,md,cn,a,b,mn=.05,choch=None):
    d=add(base(s,tf,sw),s);m=d['mod'].values;w=((m>=a)&(m<b)) if a<b else ((m>=a)|(m<b));q=d[w&(d['mode']==md)&(d.radr>=mn)]
    for k,v in cn.items(): q=q[q[k]==v]
    if choch is not None: q=q[q.typ==choch]
    return first(q)
if __name__=='__main__':
    for s in ('xau','vxau','nas','vnas','spx','eu','uj','rxau'):
        for tf in (3,5,10,15):
            for sw in (2,3,5): 
                f=sel(s,tf,sw,3,{'xd':1},360,660);print(s,'S4 FVG xd+ NY',tf,sw,l4(f,'b3'),'EOD',l4(f,'rE')[:22])
        ctx._C.clear();[os.remove(x) for x in glob.glob('/tmp/s_*')]

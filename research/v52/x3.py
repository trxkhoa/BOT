from c1 import *
from e2 import alpha
import ctx,glob,sys
T=np.dtype([("t","<i8"),("o","<f8"),("h","<f8"),("l","<f8"),("c","<f8"),("sid","<i4"),("mod","<i2"),("dow","<i2")])
def eF(s,tf,sw,md=0,a=0,b=900,mn=.05,typ=None):
    d=add(base(s,tf,sw),s);c=ctx.ctx(s);d=d[(d['mode']==md)&(d.radr>=mn)&(d['mod']<b)&(d['mod']>=a)]
    if typ is not None: d=d[d.typ==typ]
    i=np.searchsorted(c['t'],d.t.values);k=c['k'][i];dr=d.dir.values;q=np.fromfile(f'../ict/{s}.bin',dtype=T);r=c['r'];kk=c['k'];D=kk.max()+1
    eh=np.full(D,-np.inf);el=np.full(D,np.inf);m=r<120;np.maximum.at(eh,kk[m],q['h'][m]);np.minimum.at(el,kk[m],q['l'][m])
    eU=eh[k]>c['ah'][k];eD=el[k]<c['al'][k];d['g']=np.where(dr>0,eU&~eD,eD&~eU);d['g2']=np.where(dr>0,eD&~eU,eU&~eD);d['g3']=eU&eD;d['g0']=~eU&~eD;return d
if __name__=='__main__':
    for s in sys.argv[1:]:
        print('##',s)
        for tf,sw in ((5,3),(10,2),(10,3),(15,2),(15,3),(15,5),(30,2)):
            d=eF(s,tf,sw);f=first(d[d.g]);z=l4(f,'b3');al=alpha(f) if s=='xau' else (0,0,0)
            print(f'  {tf:2d} {sw} nguoc chieu troi A',z,'EOD',l4(f,'rE')[:22],f'alpha {al[0]:+.1f} t{al[1]:+.1f} c{al[2]:+.2f}','| thuan troi',l4(first(d[d.g2]),'b3')[:22],'| ca hai phia',l4(first(d[d.g3]),'b3')[:22],'| khong',l4(first(d[d.g0]),'b3')[:22])
        ctx._C.clear();[os.remove(x) for x in glob.glob('/tmp/s_*')]

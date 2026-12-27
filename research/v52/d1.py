from c1 import *
from c4f import go
import ctx,glob
R={'S1':(5,3,3,{'xd':-1,'typ':1},(1080,570)),'S2':(15,3,0,{'ab':1},(0,900)),'S3':(15,3,6,{'xd':1},(360,660))}
if __name__=='__main__':
    for k,s in (('S1','nas'),('S1','vnas'),('S1','spx'),('S1','vspx'),('S2','xau'),('S2','vxau'),('S3','xau'),('S3','vxau')):
        f=go(s,*R[k]);print('##',k,s,'n/nam %.0f'%(len(f)/((f.t.max()-f.t.min())/3.156e7)),'SL TB (ADR) %.3f'%f.radr.median(),'phan van %.0f'%f.rbp.median())
        for lab,z in (('tat ca',f),('SL>=.05',f[f.radr>=.05]),('SL>=.08',f[f.radr>=.08])):
            for c in ('rE','b1','b15','b2','b3','r3','r5'): print(f'   {lab:8s}{c:4s}',l4(z,c),'sd %.2f'%z[c].std())
        ctx._C.clear();[os.remove(x) for x in glob.glob('/tmp/s_*')]

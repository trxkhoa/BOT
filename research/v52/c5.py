from c1 import *
import ctx,glob
from c4f import go
for s in ('xau','vxau'):
    for tf in (10,12,15,20):
        for sw in (2,3,4,5): print(s,'S3',tf,sw,'NY',l4(go(s,tf,sw,6,{'xd':1},(420,660)),'rE'),'| 7-15',l4(go(s,tf,sw,6,{'xd':1},(420,900)),'rE')[:26],'|| S2 0-15h',l4(go(s,tf,sw,0,{'ab':1},(0,900)),'rE'))
    for a,b in ((360,480),(420,540),(480,600),(540,660),(600,720),(660,780),(300,660),(420,720)): print(s,'S3 15 3 gio',a//60,b//60,l4(go(s,15,3,6,{'xd':1},(a,b)),'rE'))
    ctx._C.clear();[os.remove(f) for f in glob.glob('/tmp/s_*')]
for s in ('nas','vnas','spx','vspx'):
    for tf in (3,4,5,6,7,8,10,15):
        o=[]
        for sw in (2,3,4,5): o.append(l4(go(s,tf,sw,3,{'xd':-1,'typ':1},(1080,570)),'rE')+f"| SL.08 {l4((lambda f:f[f.radr>=.08])(go(s,tf,sw,3,{'xd':-1,'typ':1},(1080,570))),'rE')[:20]}")
        print(s,'S1',tf,' || '.join(o))
    ctx._C.clear();[os.remove(f) for f in glob.glob('/tmp/s_*')]

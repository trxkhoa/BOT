from c1 import *
import ctx,glob
def go(s,tf,sw,md,cond,win,**k):
    d=add(base(s,tf,sw),s);m=d['mod'].values;a,b=win;w=((m>=a)&(m<b)) if a<b else ((m>=a)|(m<b))
    d=d[w&(d['mode']==md)];
    for q,v in cond.items(): d=d[d[q]==v]
    return first(d)
for s in ('xau','vxau','xag','nas','spx','eu','uj','rxau'):
    print('###',s)
    for tf in (5,15,30):
        for sw in (2,3,5):
            print(' S3 quet xd+',tf,sw,'NY',l4(go(s,tf,sw,6,{'xd':1},(420,660)),'rE'),'| 7-15',l4(go(s,tf,sw,6,{'xd':1},(420,900)),'rE')[:26],'| LDN',l4(go(s,tf,sw,6,{'xd':1},(120,420)),'rE')[:26])
    for tf in (5,15,30):
        for sw in (2,3,5):
            print(' S2 BOS ab',tf,sw,'0h-15h',l4(go(s,tf,sw,0,{'ab':1},(0,900)),'rE'),'| 2-7h',l4(go(s,tf,sw,0,{'ab':1},(120,420)),'rE')[:26],'| FVG',l4(go(s,tf,sw,3,{'ab':1},(0,900)),'rE')[:26],'| OB+LTF',l4(go(s,tf,sw,5,{'ab':1},(0,900)),'rE')[:26])
    ctx._C.clear()
    for f in glob.glob('/tmp/s_*'): os.remove(f)

from c1 import *
BP.update(dict(dax=.7,cac=1.,fts=1.,nik=1.2,vrut=1.5,xag=1.5,wti=2.,aud=1.2,gbp=.8,jpy=.7,au=1.2,gu=.8,uj=.7,gj=1.,ej=.8,rn13=.5,rn14=.5,neu0=.8,rn12=.5))
def S1(s,tf=5,sw=3,md=3,choch=1,win=(1080,570),mn=0.,ctx_=-1):
    d=add(base(s,tf,sw),s);m=d['mod'].values;a,b=win
    w=((m>=a)&(m<b)) if a<b else ((m>=a)|(m<b))
    d=d[(d.xd==ctx_)&w&(d['mode']==md)&(d.radr>=mn)]
    if choch is not None: d=d[d.typ==choch]
    return first(d)
if __name__=='__main__':
    for s in ('nas','vnas','spx','vspx','vrut','dax','cac','fts','nik','xau','vxau','xag','eu','gu','uj','au','gj','rnas','rn11','rn12','rn13','rn14','neu0','neu1'):
        for sw in (2,3,5):
            f=S1(s,5,sw);g=f[f.radr>=.08]
            print(f'{s:5s} sw{sw} EOD',l4(f,'rE'),'| SL>=.08ADR',l4(g,'rE'),'| 3R',l4(g,'r3')[:22])

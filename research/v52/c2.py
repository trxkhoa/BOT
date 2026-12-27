from c1 import *
def setX(s,tf=5,sw=2,mds=(3,)):
    d=add(base(s,tf,sw),s);d=d[(d.xd==-1)&((d['mod']<925)|(d['mod']>=1080))&d['mode'].isin(mds)];return d
if __name__=='__main__':
    for s in ('nas','vnas','spx','vspx'):
        print('######',s)
        for sw in (2,3,5):
            d=setX(s,5,sw);f=first(d)
            print(sw,'tat ca',l4(f,'rE'),'2R',l4(f,'r2'),'3R',l4(f,'r3'),'5R',l4(f,'r5'))
            for n,m in dict(mua=f.dir>0,ban=f.dir<0,choch=f.typ==1,bos=f.typ==0,quet=f.swp==1,kquet=f.swp==0,t60=f.t60>0,t60n=f.t60<0,t240=f.t240>0,t240n=f.t240<0,tD=f.tD>0,tDn=f.tD<0,dem=(f['mod']>=1080)|(f['mod']<120),ldn=(f['mod']>=120)&(f['mod']<420),ny0=(f['mod']>=420)&(f['mod']<570),ny1=(f['mod']>=570)&(f['mod']<720),pm=(f['mod']>=720)&(f['mod']<930),big=f.big>1,sm=f.radr<.1,md_=(f.radr>=.1)&(f.radr<.25),lg=f.radr>=.25).items(): print(f'   {n:6s}',l4(f[m],'rE'),'3R',l4(f[m],'r3')[:22])

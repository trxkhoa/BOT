from c1 import *
from e3 import sel
from e2 import alpha,B
import ctx,glob
def dd(x): c=np.cumsum(x);return (np.maximum.accumulate(np.r_[0,c])[1:]-c).max()
def show(n,f,c='b3'):
    a=alpha(f,c) if f.t.min()<1.4e9 and f.sym.iloc[0] in('xau','nas','spx','eu') else (0,0,0);yr=(f.t.max()-f.t.min())/3.156e7
    print(f'{n:34s}',l4(f,c),f'{len(f)/yr:.0f}/nam win {(f[c]>.02).mean():.0%} DD {dd(f.sort_values("te")[c].values):.0f} | alpha {a[0]:+.1f}R/nam t{a[1]:+.1f} corr vang {a[2]:+.2f} m2 {(f[c]**2).mean():.1f}')
S2=sel('xau',15,3,0,{'ab':1},0,900);S3=sel('xau',15,3,6,{'xd':1},360,660)
show('S2',S2);show('S3',S3)
q=pd.concat([S2.assign(k=2),S3.assign(k=3)]).sort_values('t');keep=[];last={}
for r in q.itertuples():
    if last.get(r.sid,0)<=r.t: keep.append(r.Index);last[r.sid]=r.te;
    else: keep.append(None)
one=q[[k is not None for k in keep]];show('S2+S3 mot vi the',one);print(one.k.value_counts().to_dict());show('S2+S3 song song',q)
show('S3 khi S2 dang mo',q[[k is None for k in keep]]) if sum(k is None for k in keep)>30 else 0
# S3 nguoc lai: chi S2 som truoc 6h
for a,b in ((0,420),(0,600),(120,900),(0,900)): show(f'S2 gio {a//60}-{b//60}',sel('xau',15,3,0,{'ab':1},a,b))
S2w=sel('xau',15,3,0,{'ab':1},0,900)
for n,m in dict(BOS=S2w.typ==0,CHoCH=S2w.typ==1,quet=S2w.swp==1,kquet=S2w.swp==0,FVG=S2w.fvg>0,kFVG=S2w.fvg==0,h1=S2w.t60>0,h1n=S2w.t60<0,h4=S2w.t240>0,h4n=S2w.t240<0,d1=S2w.tD>0,d1n=S2w.tD<0,xd=S2w.xd==1,xd0=S2w.xd==0,xdn=S2w.xd==-1,sl1=S2w.radr<.12,sl2=(S2w.radr>=.12)&(S2w.radr<.25),sl3=S2w.radr>=.25,mua=S2w.dir>0,ban=S2w.dir<0).items(): show('  S2 '+n,S2w[m.values])
for s in ('nas','spx'):
    for sw in (2,3,5):
        f=sel(s,5,sw,3,{'xd':-1},1080,570,choch=1);show(f'S1 {s} sw{sw}',f)
    f=sel(s,5,3,3,{'xd':-1},1080,570,choch=1)
    for n,m in dict(mua=f.dir>0,ban=f.dir<0,quet=f.swp==1,kquet=f.swp==0,h4=f.t240>0,h4n=f.t240<0,d1=f.tD>0,d1n=f.tD<0,sl08=f.radr>=.08).items(): show('  S1 '+n,f[m.values])
for tf in (15,30):
    for sw in (2,3): show(f'S3 eu {tf} {sw}',sel('eu',tf,sw,6,{'xd':1},360,660))

from cl import *
CO=('r1','r2','r3','rt','rmid','ropp','ropp3')
for H in (240,60,1440):
    for mode,tf in ((0,15),(1,15),(2,15),(1,5),(3,5)):
        if H==60 and tf==15 and mode: continue
        if H==1440 and mode==0: continue
        for s in ('xau','nas','spx','jpy'):
            d=CR(s,H=H,mode=mode,tf=tf,bp=BP[s]);is_=d[d.y<=2018];b=max(CO,key=lambda c:is_[c].mean())
            print(f'H{H} mode{mode} tf{tf} {s:4s} n{len(d):6d} SL% {(d.risk/d.entry).median()*100:.2f}',' '.join(f'{c}{d[c].mean():+.3f}' for c in CO),'| IS tốt nhất',b,F(d,b))
print('ngẫu nhiên');
for mode,tf in ((0,15),(1,15),(3,5)):
    d=pd.concat([CR(s,H=240,mode=mode,tf=tf,bp=0,slip=0) for s in ('rxau','rnas','rn11')]);print(mode,tf,' '.join(f'{c}{d[c].mean():+.3f}' for c in CO),'t r2 %.1f'%st(d,'r2')[2])

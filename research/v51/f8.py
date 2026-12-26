from f7 import *
O=pickle.load(open('f7.pkl','rb'))
def h(d):
    f=lambda m:'%+.3f(%5d)'%(d.rt[m].mean(),m.sum()) if m.sum()>60 else '      -      ';t=d.rt.mean()/d.rt.std()*len(d)**.5 if len(d)>60 else np.nan
    return ' '.join(f((d.y>=a)&(d.y<=b)) for a,b in PER)+f' | {d.rt.mean():+.3f} t{t:+.1f}'
for wn,D in O.items():
    for mode in (1,0):
        d=D[D['mode']==mode];print('\n###',wn,'chạm' if mode else 'đóng nến',h(d))
        F={'cùng xu hướng D1':d.brk>0,'D1 trung tính':d.brk==0,'ngược D1':d.brk<0,'vùng hẹp <=0,3':d.rng<=.3,'vùng hẹp <=0,2':d.rng<=.2,'mạnh 1h>1':d.st12>1,'mạnh 1h<0,3':d.st12<.3,'mạnh 4h>1':d.st48>1,'mạnh 4h<0':d.st48<0,'mạnh 1d>0,5':d.st288>.5,'mạnh 1d<0':d.st288<0,'mạnh 5d>0,5':d.st1440>.5,'mạnh 5d<-0,5':d.st1440<-.5,'mạnh 20d>0,5':d.st5760>.5,'mạnh 20d<-0,5':d.st5760<-.5}
        for n,m in F.items(): print(f'{n:18s}',h(d[m]))

from kelport2 import *
O={}
fx=lambda p,c:(lambda s,e:run('fix',p,c,s,e))
def runfix(p,cap0,s,e,edge):
    global R
    import kelport as kp
    old=kp.R; kp.R=old-np.array([MU[m] for m in MO])*(1-edge); z=run('fix',p,cap0,s,e); kp.R=old; return z
for ed in (1.,.5,0.):
    for nm,fn in (('Cố định 0,25%',lambda s,e:runfix(.25,100000,s,e,ed)),('Cố định 0,5%',lambda s,e:runfix(.5,100000,s,e,ed)),('Cố định 1%',lambda s,e:runfix(1.,100000,s,e,ed)),('Kelly 0,5',lambda s,e:run2(.5,100000,s,e,grow=False,edge=ed)),('Kelly 0,75',lambda s,e:run2(.75,100000,s,e,grow=False,edge=ed)),('Kelly 1',lambda s,e:run2(1.,100000,s,e,grow=False,edge=ed)),('Kelly 1,5',lambda s,e:run2(1.5,100000,s,e,grow=False,edge=ed))): O[ed,nm]=summ(f'{ed:.0%} {nm}',fn)
C={}
print('12 tháng gần nhất')
for cap0 in (2500,5000,10000,25000,100000):
    z=run2(1.,cap0,'2025-11-13','2026-11-13',grow=False);C[cap0]=z;print(cap0,{k:(round(float(v),3) if not isinstance(v,dict) else v) for k,v in z.items()})
    C[cap0,'y']=[run2(1.,cap0,f'{y}-01-01',f'{y+1}-01-01',grow=False)['ret'] for y in range(2011,2026)]
for cap0 in (2500,5000,10000,100000): C[cap0,'s']=summ(f'vốn {cap0} Kelly 1',lambda s,e:run2(1.,cap0,s,e,grow=False))
for o in (0,1.,1.5,2.): summ(f'trần tổng {o}',lambda s,e:run2(1.,100000,s,e,grow=False,opn=o))
M4=[K[0],K[1],K[2],K[5]];C['4']=summ('4 biểu đồ như bạn chạy, Kelly 1',lambda s,e:run2(1.,10000,s,e,grow=False,models=M4))
pickle.dump((O,C),open(P_+'kel4.pkl','wb'))

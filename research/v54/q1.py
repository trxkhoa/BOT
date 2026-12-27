from Q import *
import time
O={}
for nm in (sys.argv[1:] or list(NOW)):
    d,s,bp,em,t,sl,tp,risk=setup(nm);t0=time.time();P=pools(d,s);TP={'v5.30':tp};mi={}
    for c,l in (('D','DW'),('W','W'),('H','DWH'),('E','E')):
        for m in (1,1.5,2,3,4,5):
            if c=='E' and m>3: continue
            x,ms=pick(P,d,risk,l,m,fb=tp);TP[f'{c}{m:g}']=x;mi[f'{c}{m:g}']=ms.mean()
    B={'yên':(0,0),'v5.30':BE[NOW[nm][1]]}
    r,h,n=eng(s,d,{'x':sl},TP,bp,em=em,be=B,tend=t)          # đóng cuối phiên
    t5=np.maximum(t,d.t.values+5*86400);r5,h5,_=eng(s,d,{'x':sl},TP,bp,em=em,be={'yên':(0,0)},tend=t5)   # giữ tới khi chạm SL/TP
    y=d.y.values;O[nm]=dict(d=d.drop(columns='lad'),r=r[:,0],h=h[:,0].astype('i1'),r5=r5[:,0,0],h5=h5[:,0,0].astype('i1'),TP=n,tp=TP,mis=mi,risk=risk)
    print(f'\n== {nm} n={len(d)} ({time.time()-t0:.0f}s)')
    for k in ['Không TP','v5.30']+[f'{c}{m:g}' for c in 'DWH' for m in (1,1.5,2,3,4,5)]+['E1','E1.5','E2','E3']+['1R','2R','3R','4R','5R']:
        i=n.index(k);a=r[:,0,0,i];b=r[:,0,1,i];c=r5[:,0,0,i];f=lambda x:'%+.3f t%5.2f 19+%5.2f'%(x.mean(),tst(x),tst(x[y>=2019]))
        print('%-9s yên %s w%2.0f h%2.0f | dời SL %s | giữ tới cùng %s | thiếu %.0f%%'%(k,f(a),100*(a>.02).mean(),100*(h[:,0,0,i]==3).mean(),f(b),f(c),100*mi.get(k,0)))
pickle.dump(O,open('q1.pkl','wb'))

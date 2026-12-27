from q3 import *
nm='NAS100 vùng nhiễu'
for q in [nm,OA[nm]]:
    NOW.setdefault(q,NOW[nm]);d,s,bp,em,t,S,T=get(q);t0=day_end(d,s);P=pools(d,s);tp0=setup(q)[6];y=d.y.values;p=d.plan.values;dr=d.dir.values;adr=d.adr.values
    for k in (.075,.1,.125,.15,.175,.2,.225,.25,.3):
        sl=p-dr*k*adr;risk=abs(p-sl);TP={}
        for m in (2,3,4,6): TP[f'≥{m}R'],_=liq(P,d,risk,m,1,tp0)
        TP['≥0,9 ADR'],_=liq(P,d,.3*adr,3,1,tp0)
        for b in (bp,2*bp):
            r,h,n=eng(s,d,{'x':sl},TP,b,em=em,be={'yên':(0,0)},tend=t0);r=r[:,0,0];o=[]
            for i,c in enumerate(n):
                z=r[:,i];o.append('%s %+.3f t%.2f (%.2f/%.2f) thắng %.0f%% m2 %.2f'%(c,z.mean(),tst(z),tst(z[y<=2018]),tst(z[y>=2019]),100*(z>.02).mean(),(z**2).mean()))
            print(q[-8:],'SL %.3f phí x%d'%(k,round(b/bp)),' | '.join(o[1:]))

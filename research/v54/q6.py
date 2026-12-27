# Để yên + TP thanh khoản: SL nào hợp? (thử lại toàn bộ thang SL)
from q3 import *
for nm in ['Vàng phá vùng Á','USDJPY phá vùng Á','NAS100 vùng nhiễu','NAS100 trước giờ mở cửa','NAS100 ICT 10h','SP500 ICT 10h','USDJPY giờ chốt: mua','USDJPY giờ chốt: bán','Vàng SMC2','NAS100 SMC1','SP500 SMC1 mua']:
    for q in [nm]+([OA[nm]] if nm in OA else []):
        NOW.setdefault(q,NOW[nm]);d,s,bp,em,t,S,T=get(q);t0=day_end(d,s) if 'nhiễu' in q else t;P=pools(d,s);tp0=setup(q)[6];o=[];y=d.y.values
        for k,sl in S.items():
            sl=np.asarray(sl,float);risk=abs(d.plan.values-sl);x,sr=liq(P,d,risk,3,1,tp0);r,h,n=eng(s,d,{'x':sl},{'l':x},bp,em=em,be={'yên':(0,0)},tend=t0);r=r[:,0,0,n.index('l')];o.append('%s%s %.2f/%.2f/%.2f'%('*' if k==NOW[q][0] else '',k,tst(r),tst(r[y<=2018]),tst(r[y>=2019]) if (y>=2019).sum()>30 else 0))
        print('%-32s'%q,' | '.join(o))

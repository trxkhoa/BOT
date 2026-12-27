# TP ở thanh khoản có hơn TP cùng khoảng cách nhưng không ở thanh khoản? Lấy khoảng cách TP (theo biên độ ngày) của lệnh khác, giữ ≥3R
from q2 import *
A=pickle.load(open('q3.pkl','rb'));k='3R/1';rng=np.random.default_rng(3);N=40;tot=[];
for x in list(NOW):
    if 'Oanda' in x: continue
    a=A[x];n=a['n'];d,s,bp,em,t,sl,tp,risk=setup(x);t0=day_end(d,s) if 'nhiễu' in x else t;L=a['TP'][k];dr=d.dir.values;p=d.plan.values;adr=d.adr.values;D=dr*(L-p)/adr;m=a['SR'][k]<3;TP={'thật':L}
    for j in range(N):
        o=D.copy();ix=np.flatnonzero(m);pm=rng.permutation(ix);o[ix]=D[pm];o=np.maximum(o,3*risk/adr);TP[f'g{j}']=np.where(m,p+dr*o*adr,L)
    r,h,nn=eng(s,d,{'x':sl},TP,bp,em=em,be={'yên':(0,0)},tend=t0);r=r[:,0,0][m];h=h[:,0,0][m];T0=r[:,1].mean();G=r[:,2:2+N].mean(0);H0=(h[:,1]==3).mean();HG=(h[:,2:2+N]==3).mean(0);tt=np.array([tst(r[:,1+j]) for j in range(N+1)])
    tot.append(tt);print('%-26s thanh khoản %+.3f chạm %.1f%% t %.2f | cùng khoảng cách %+.3f (%.3f) chạm %.1f%% t %.2f | thanh khoản hơn %d/%d'%(x,T0,100*H0,tt[0],G.mean(),G.std(),100*HG.mean(),tt[1:].mean(),(tt[0]>tt[1:]).sum(),N))
T=np.array(tot);c=(np.maximum(T,0)**2).sum(0)**.5;print('gộp: thanh khoản t %.2f, cùng khoảng cách %.2f ± %.2f, hơn %d/%d'%(c[0],c[1:].mean(),c[1:].std(),(c[0]>c[1:]).sum(),N));pickle.dump(T,open('q5.pkl','wb'))

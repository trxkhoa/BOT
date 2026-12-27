# Phanh: n>=30 và z<-2 thì cắt nửa cỡ lệnh. So với không phanh, chế độ để yên, 10 biểu đồ
import kelport211 as M
from kelport211 import *
import inspect
src=inspect.getsource(run2)
a="pct=min(par*one,cap)";assert src.count(a)==1
src=src.replace("def run2(","def run3(").replace("models=None,","models=None,brake=1.,zt=-2.,nmin=30,").replace(a,a+"\n            if brake<1 and s[2]>=nmin:\n                va=m2-mu*mu;zz=(s[0]/s[2]-2*mu0)/np.sqrt(max(va,1e-9)/s[2])\n                if zz<zt: pct*=brake;sk['phanh']=sk.get('phanh',0)+1")
exec(src)
L=K[:7]+K[9:12]
if __name__=='__main__':
    for ed in (1.,.5,0.):
        for span,st in ((1,pd.date_range('2011-01-01','2025-10-01',freq='MS')),(3,pd.date_range('2011-01-01','2023-10-01',freq='2MS'))):
            for br in (1.,.5,0.):
                x=[run3(1.,10000,s,s+pd.DateOffset(years=span),grow=False,models=L,edge=ed,brake=br) for s in st];r=np.array([z['ret'] for z in x]);d=np.array([z['dd'] for z in x]);t=np.mean([z['sk'].get('phanh',0)/max(z['tot'],1) for z in x])
                print(f"lợi thế x{ed} {span} năm phanh x{br}: giữa {np.median(r):+.1%} xấu 5% {np.percentile(r,5):+.1%} DD95 {np.percentile(d,95):.1%} lỗ {(r<0).mean():.0%} | bị phanh {t:.1%} số lệnh")

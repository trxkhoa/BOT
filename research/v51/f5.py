# giờ trong ngày: lợi suất TB (phần vạn) theo khung giờ NY, từng giai đoạn; và chiến lược giữ vị thế một khung giờ
from f1 import *
import warnings;warnings.filterwarnings('ignore')
def mins(s,step=30):
    a=np.fromfile(s+'.bin',dtype=DT);m=(a['mod'].astype(int)-1080)%1440;ok=m<1380;a=a[ok];m=m[ok];k=a['sid'].astype(np.int64)*100+m//step;i=np.r_[0,np.flatnonzero(np.diff(k))+1]
    d=pd.DataFrame({'sid':a['sid'][i],'b':m[i]//step,'o':np.log(a['o'][i])});return d.pivot(index='sid',columns='b',values='o')
if __name__=='__main__':
    for s,c in C_.items():
        P=mins(s);R=P.diff(axis=1).shift(-1,axis=1)*1e4;y=pd.to_datetime(R.index,unit='D').year;n=R.shape[1];best=[]
        for i in range(0,n-1):
            for L in (2,4,6,8,10,12,16):
                if i+L>=n: continue
                x=(P.iloc[:,i+L]-P.iloc[:,i])*1e4;x=x[x.abs()<500].dropna();yy=pd.to_datetime(x.index,unit='D').year;t=x.mean()/x.std()*len(x)**.5
                q=[x[(yy>=a)&(yy<=b)].mean() for a,b in PER];best.append((abs(t),t,i,L,x.mean(),q))
        best.sort(reverse=True)
        print(f'## {NMF[s]} phí vòng {c+1}bp')
        for _,t,i,L,m,q in best[:4]:
            h=lambda z:f'{((18*60+z*30)%1440)//60}:{((18*60+z*30)%1440)%60:02d}';print(f'   {h(i)}->{h(i+L)} TB {m:+.2f}bp t{t:+.1f} kỳ',' '.join('%+.2f'%v for v in q))

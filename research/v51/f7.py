# đặc trưng cho mọi lần phá vùng trên mọi cặp: xu hướng ngày, sức mạnh đồng tiền, độ rộng vùng
from f1 import *
import pickle,os
CC=dict(gj=('GBP','JPY'),ej=('EUR','JPY'),cj=('CHF','JPY'),uj=('USD','JPY'),eu=('EUR','USD'),gu=('GBP','USD'),au=('AUD','USD'),aj=('AUD','JPY'),eg=('EUR','GBP'),uc=('USD','CHF'),uca=('USD','CAD'))
WN={'Á 20-24':dict(r0=1200,r1=0),'Á 18-22':dict(r0=1080,r1=1320),'Á 19-22':dict(r0=1140,r1=1320),'0-3':dict(r0=0,r1=180),'2-3':dict(r0=120,r1=180),'3-3:30':dict(r0=180,r1=210),'3-4':dict(r0=180,r1=240),'8-8:30':dict(r0=480,r1=510),'5-8':dict(r0=300,r1=480)}
def closes(s,tf=5):
    a=np.fromfile(s+'.bin',dtype=DT);k=a['t']//(tf*60);i=np.r_[np.flatnonzero(np.diff(k)),len(a)-1];return pd.Series(np.log(a['c'][i]),index=(k[i]+1)*tf*60)
if __name__=='__main__':
    P=[s for s in CC];CL=pd.DataFrame({s:closes(s) for s in P}).sort_index().ffill(limit=12)
    cur=['USD','EUR','JPY','GBP','CHF','AUD','CAD']
    # sức mạnh đồng tiền = trung bình lợi suất chuẩn hoá của các cặp có đồng đó
    vol=CL.diff().rolling(288*20,min_periods=2000).std()
    def strength(h):
        r=(CL-CL.shift(h))/(vol*np.sqrt(h));o={}
        for c in cur:
            z=[r[s]*(1 if CC[s][0]==c else -1) for s in P if c in CC[s]];o[c]=pd.concat(z,axis=1).mean(axis=1)
        return pd.DataFrame(o)
    ST={h:strength(h) for h in (12,48,288,288*5,288*20)};idx=CL.index.values
    OUT={}
    for wn,w in WN.items():
        L=[]
        for s in P:
            for mode in (1,0):
                d=D1(s,bp=C_[s],slip=.5,mode=mode,k=5,sl=0,**w).sort_values('t').reset_index(drop=True);d['mode']=mode;d['s']=s;a,v=bars(s)
                hh=htf(a,1440,1020);j=np.maximum(np.searchsorted(hh.t1.values,d.t.values,side='right')-1,0);d['brk']=hh.brk.values[j]*d.dir.values
                k=np.maximum(np.searchsorted(idx,d.t.values,side='right')-1,0)
                for h,S_ in ST.items(): d[f'st{h}']=(S_[CC[s][0]].values[k]-S_[CC[s][1]].values[k])*d.dir.values
                # sức mạnh của riêng đồng "chủ đạo" không tính chính cặp này
                d['rk']=d.risk/d.atr;d['cost']=(C_[s]+.5)*1e-4*d.entry/d.risk;L.append(d)
        OUT[wn]=pd.concat(L,ignore_index=True);print(wn,len(OUT[wn]),flush=True)
    pickle.dump(OUT,open('f7.pkl','wb'))

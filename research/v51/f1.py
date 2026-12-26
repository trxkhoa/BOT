from ctx import *
import numpy as np
C_=dict(gj=1.,ej=.8,cj=1.3,uj=.7,eu=.8,gu=.8,au=1.2,aj=1.2,eg=1.2,uc=1.2,uca=1.2,xau=.5)
NMF=dict(gj='GBPJPY',ej='EURJPY',cj='CHFJPY',uj='USDJPY',eu='EURUSD',gu='GBPUSD',au='AUDUSD',aj='AUDJPY',eg='EURGBP',uc='USDCHF',uca='USDCAD',xau='XAUUSD')
PER=((2005,2009),(2010,2018),(2019,2022),(2023,2026))
def g(d,c='rt'):
    x=d[c];o=' '.join('%+.3f'%d[(d.y>=a)&(d.y<=b)][c].mean() if ((d.y>=a)&(d.y<=b)).sum()>=40 else '   -  ' for a,b in PER);return f'n{len(d):5d} {x.mean():+.3f} t{x.mean()/x.std()*len(x)**.5:+.1f} | {o}'
if __name__=='__main__':
    print('Phá vùng Á 20-24, luật USDJPY đang dùng, không chỉnh gì')
    for s,c in C_.items():
        d=D1(s,bp=c,slip=.5,**A_);z=D1(s,bp=0,slip=0,**A_);print(f'{NMF[s]:7s} phí {c}+0.5bp',g(d),'|| không phí',g(z),'SL%% %.2f'%((d.risk/d.entry).median()*100))

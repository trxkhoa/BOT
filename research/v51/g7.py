from g1 import *
from m1 import ap
import pickle
DY=(10,15,20,25,30);G=gdays(days=DY);O={}
LEG=(('USDJPY','uj',(0,0),(9,55),1,.3,'mua 0:00-9:55'),('USDJPY','uj',(9,55),(15,0),-1,.2,'bán 9:55-15:00'),('EURJPY','ej',(9,55),(15,0),-1,.2,'bán 9:55-15:00'),('GBPJPY','gj',(9,55),(15,0),-1,.2,'bán 9:55-15:00'),('AUDJPY','aj',(9,55),(15,0),-1,.2,'bán 9:55-15:00'),('CHFJPY','cj',(9,55),(15,0),-1,.2,'bán 9:55-15:00'))
if __name__=='__main__':
    allb=pd.DatetimeIndex([x for x in pd.date_range('2005-01-05','2026-10-08',freq='B') if not bank(x)])
    G6=gdays()
    for nm,s,a,b,dr,k,lab in LEG:
        c=C_[s];D0=G[(G.month!=12)|(G.day!=25)] if dr>0 else G;d=trade(s,D0,a,b,dr,c,adrk=k);print('\n##',nm,lab,gg(d));O[nm,lab]=d
        print('  E[R2] %.2f  thắng %.0f%%  SL trung vị %.1f phần vạn'%((d.rt**2).mean(),(d.rt>0).mean()*100,(d.risk/d.entry*1e4).median()))
        d['x']=d.rt
        for l2,p in (('BE1',dict(be=1.,off=.05)),('BE1.5',dict(be=1.5,off=.05)),('BE2',dict(be=2.,off=.05)),('BE3',dict(be=3.,off=.05)),('trail 1.5/1.5',dict(trail_b=1.5,trail_k=1.5)),('TP2',dict(tp=2.))):
            r,w=ap(s,d,c,**p);q=d.assign(rt=r);print('  ',l2,gg(q))
        # giả dược: dời lịch
        for off in (1,2,3,4):
            days=tuple(x-off for x in DY);P_=pd.DatetimeIndex([x for x in gdays(days=days) if x not in G6]);print('   lịch lùi',off,'ngày',gg(trade(s,P_,a,b,dr,c,adrk=k)))
        N=allb.difference(G6);n_=trade(s,N,a,b,dr,c,adrk=k);print('   mọi ngày thường',gg(n_));O[nm,lab,'thường']=n_
        y=d.groupby('y').rt.agg(['size','mean','sum']).round(2);print('  theo năm',' '.join(f'{i%100}:{r["sum"]:+.0f}' for i,r in y.iterrows()))
    pickle.dump(O,open('fixtr.pkl','wb'))

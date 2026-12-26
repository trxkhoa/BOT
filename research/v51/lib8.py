from g1 import *
from f2 import load,S as SS,NL
import pickle
from dl import D1
A8=dict(r0=1200,r1=0,mode=1,sl=0)
O={};sc=[]
for s in ['eu','uj','gu','uca','au','uc','ej','gj','aj','cj','eg']+NL:
    o=load(s);sel=o[(o.Td>2.5)&(o.Nd>=300)];sc.append((NMF.get(s,'Giá ngẫu nhiên'),C_.get(s),len(o),float((o.M>0).mean()),float(o['T'].max()),len(sel),float(sel.Mo.mean()) if len(sel) else None,float((sel.Mo>0).mean()) if len(sel) else None))
O['scan']=sc
def p4(d,c='rt'): return [float(d[(d.y>=a)&(d.y<=b)][c].mean()) if ((d.y>=a)&(d.y<=b)).sum()>=40 else None for a,b in PER]
def q(d,c='rt'): x=d[c];return [int(len(d)),float(x.mean()),float(x.mean()/x.std()*len(x)**.5)]+p4(d,c)
r=[]
for s in ['uj','ej','gj','aj','cj','eu','gu','au','uc','uca','eg']:
    d=D1(s,bp=C_[s],slip=.5,**A8);z=D1(s,bp=0,slip=0,**A8);r.append([NMF[s]]+q(d)+[float(z.rt.mean())])
O['asia']=r
DY=(10,15,20,25,30);G=gdays(days=DY);G6=gdays();allb=pd.DatetimeIndex([x for x in pd.date_range('2005-01-05','2026-10-08',freq='B') if not bank(x)]);N_=allb.difference(G6)
nx=lambda D0:D0[(D0.month!=12)|(D0.day!=25)]
LEG=(('USDJPY mua','uj',(0,0),(9,55),1,.3),('USDJPY bán','uj',(9,55),(15,0),-1,.2),('EURJPY bán','ej',(9,55),(15,0),-1,.2),('GBPJPY bán','gj',(9,55),(15,0),-1,.2))
rb=[]
for nm,s,a,b,dr,k in LEG:
    c=C_[s];D0=nx(G) if dr>0 else G;rb.append([nm,'Đúng luật của bot']+q(trade(s,D0,a,b,dr,c,adrk=k)))
    for off in (1,2,3,4): rb.append([nm,f'Lịch giả: lùi {off} ngày']+q(trade(s,pd.DatetimeIndex([x for x in gdays(days=tuple(x-off for x in DY)) if x not in G6]),a,b,dr,c,adrk=k)))
    rb.append([nm,'Mọi ngày làm việc khác']+q(trade(s,N_,a,b,dr,c,adrk=k)))
    rb.append([nm,'Phí và trượt giá gấp đôi']+q(trade(s,D0,a,b,dr,2*c,slip=1.,adrk=k)))
    if dr<0:
        rb.append([nm,'Vào trễ 1 phút (9:56)']+q(trade(s,D0,(9,56),b,dr,c,adrk=k)));rb.append([nm,'Vào trễ 5 phút (10:00)']+q(trade(s,D0,(10,0),b,dr,c,adrk=k)))
        rb.append([nm,'Đóng sớm lúc 10:20']+q(trade(s,D0,a,(10,20),dr,c,adrk=k)));rb.append([nm,'Đóng lúc 12:00']+q(trade(s,D0,a,(12,0),dr,c,adrk=k)))
    else:
        rb.append([nm,'Mua từ 23:00 hôm trước']+q(trade(s,D0-pd.Timedelta(days=1),(23,0),b,dr,c,adrk=k,entry_day=1)));rb.append([nm,'Mua từ 2:00']+q(trade(s,D0,(2,0),b,dr,c,adrk=k)))
O['rb']=rb
dd=[]
for k in (5,10,15,20,25,30): dd.append([f'Ngày {k}']+[q(trade(s,nx(gdays(days=(k,))) if dr>0 else gdays(days=(k,)),a,b,dr,C_[s],adrk=kk))[1] for nm,s,a,b,dr,kk in LEG])
O['dom']=dd
# nhân đôi trên cặp khác
O['oth']=[[nm]+q(trade(s,G,(9,55),(15,0),-1,C_[s],adrk=.2)) for nm,s in (('CHFJPY','cj'),('AUDJPY','aj'),('EURUSD (đổi chiều: mua)','eu'))[:2]]
pickle.dump(O,open('../ea2/lib8.pkl','wb'))
for k,v in O.items(): print(k);[print('  ',[round(x,3) if isinstance(x,float) else x for x in z]) for z in v]

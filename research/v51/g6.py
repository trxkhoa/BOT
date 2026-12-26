from g1 import *
G=gdays()
def md(d): return d.assign(md=np.select([d.d.dt.day<=5,d.d.dt.day<=10,d.d.dt.day<=15,d.d.dt.day<=20,d.d.dt.day<=25],[5,10,15,20,25],30))
Dy={k:gdays(days=(k,)) for k in (5,10,15,20,25,30)}
print('== theo ngày trong tháng');R={}
for nm,s,a,b,dr,k in (('USDJPY mua 0:00->9:55','uj',(0,0),(9,55),1,.3),('USDJPY bán ->15:00','uj',(9,55),(15,0),-1,.2),('EURJPY bán ->15:00','ej',(9,55),(15,0),-1,.2),('GBPJPY bán ->15:00','gj',(9,55),(15,0),-1,.2),('CHFJPY bán ->15:00','cj',(9,55),(15,0),-1,.2)):
    for x,D in Dy.items(): print(f'{nm:24s} ngày {x:2d}',gg(trade(s,D,a,b,dr,C_[s],adrk=k)))
    late=gdays(days=(15,20,25,30));R[nm]=trade(s,G,a,b,dr,C_[s],adrk=k);print(f'{nm:24s} TỪ 15',gg(trade(s,late,a,b,dr,C_[s],adrk=k)))
b1=D1('uj',bp=.7,slip=.5,**A_);b2=D1('uj',bp=.7,slip=.5,r0=1080,r1=1260,mode=1,sl=0);b3=D1('ej',bp=.8,slip=.5,**A_);b4=D1('ej',bp=.8,slip=.5,r0=1080,r1=1260,mode=1,sl=0)
for n,d in (('USDJPY 20-24',b1),('USDJPY 18-21',b2),('EURJPY 20-24',b3),('EURJPY 18-21',b4)): print(n,g(d));R[n]=d
day=lambda d:d.groupby((d.t+0)//86400).rt.sum()
M=pd.DataFrame({k:day(v) for k,v in R.items()});print(M.corr().round(2).to_string())
m=M[M.index>=pd.Timestamp('2010-01-01').timestamp()//86400].fillna(0)
def sh(x): return x.mean()/x.std()*np.sqrt(260)
for L in (['USDJPY 20-24'],['USDJPY 18-21'],['USDJPY 20-24','USDJPY 18-21'],['USDJPY 20-24','USDJPY mua 0:00->9:55','USDJPY bán ->15:00'],['USDJPY 20-24','USDJPY 18-21','USDJPY mua 0:00->9:55','USDJPY bán ->15:00'],['USDJPY 20-24','USDJPY 18-21','USDJPY mua 0:00->9:55','USDJPY bán ->15:00','EURJPY bán ->15:00','GBPJPY bán ->15:00'],['USDJPY 20-24','USDJPY 18-21','USDJPY mua 0:00->9:55','USDJPY bán ->15:00','EURJPY bán ->15:00','GBPJPY bán ->15:00','EURJPY 20-24']): x=m[L].sum(axis=1);print('Sharpe %.2f'%sh(x),'R/năm %.0f'%(x.sum()/16.7),L)

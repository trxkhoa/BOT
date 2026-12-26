import s3;from s3 import *
NEW=('eur','gbp','aud','jpy','xag','fts','nik','dax','cac','wti');COST=dict(eur=.7,gbp=.8,aud=1.2,jpy=.7,xag=5,fts=1,nik=2.5,dax=.7,cac=1.2,wti=4,nas=.5,spx=.7,xau=.5)
for s in NEW: s3.DD[s]=daily(s)
def cand(s,tf,bp): return add(one(s,dict(ws=600,we=660,cancel=690,tf=tf,ent=2,sl=2,bp=bp,mask=3)))
def flt(d): return d[(d.mido>0)&d.prem.astype(bool)&(d.dow<=2)]
if __name__=='__main__':
    for tf in (3,2,5):
        print('######## tf',tf);AL=[];A0=[]
        for s in NEW+SY:
            f=flt(cand(s,tf,COST[s]));z=flt(cand(s,tf,0));
            if s in NEW: AL.append(f);A0.append(z)
            if tf==3: print(f'{s:4s} phí {COST[s]}bp r2',sp(f),'cả kỳ %d %+.3f t%+.1f'%st(f),'| r1 %+.3f r3 %+.3f'%(f.r1.mean(),f.r3.mean()),'| không phí %+.3f t%+.1f'%st(z)[1:],'SL%% %.2f'%((f.risk/f.entry).median()*100))
        A=pd.concat(AL);Z=pd.concat(A0);print('GỘP 10 thị trường mới, có phí:',' '.join(c+' %d %+.3f t%+.1f'%st(A,c) for c in ('r1','r2','r3','rd','rt')));print('   không phí:',' '.join(c+' %+.3f t%+.1f'%st(Z,c)[1:] for c in ('r1','r2','r3','rd','rt')),'| theo kỳ',sp(Z))
        fx=Z[Z.sym.isin(['eur','gbp','aud','jpy'])];ix=Z[Z.sym.isin(['fts','nik','dax','cac'])];print('   FX không phí',sp(fx),'| chỉ số khác',sp(ix))
    # bo loc khac tren thi truong moi, khong phi
    D=pd.concat([cand(s,3,0) for s in NEW]);mp=(D.mido>0)&D.prem.astype(bool)
    for nm,m in (('không lọc',D.r2>-9),('midnight+premium',mp),('T2-T4',D.dow<=2),('T5-T6',D.dow>=3)): print(f'{nm:20s}',sp(D[m]),st(D[m]))

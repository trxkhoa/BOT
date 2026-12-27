import pandas as pd,numpy as np
from L import st
B=lambda v:bin(int(v)).count('1')
def rd2(f):
    P={};R=[]
    for l in open(f'../ea2/v52/{f}.csv',encoding='utf-8-sig'):
        x=l.rstrip('\r\n').split(';')
        if x[0]=='PHANTICH' and x[5]=='VAOLENH': P[x[1]]=(int(x[25]),x[28],int(x[29]),int(x[30]))
        if x[0]=='KETQUA' and x[4]=='THAT' and x[1] in P: R.append((x[1],float(x[3]),x[5],x[6])+P[x[1]])
    d=pd.DataFrame(R,columns=['id','R','tin','tout','type','lean','smc','ict']);d['t']=pd.to_datetime(d.tin,format='%Y.%m.%d %H:%M');d['y']=d.t.dt.year;d['S']=d.smc.map(B);d['I']=d.ict.map(B);d['sid']=d.t.dt.date;d['dir']=np.where(d.id.str.endswith('-M'),1,-1);d['f']=f;return d
def ln(d):
    n,m,t=st(d.R.values,pd.factorize(d.sid)[0]);s=f'{n:5d} {m:+.3f} t{t:+4.1f} |'
    for a,b in ((2010,2018),(2019,2022),(2023,2026)): z=d[(d.y>=a)&(d.y<=b)].R;s+=f'{len(z):5d} {z.mean() if len(z)>=20 else np.nan:+.3f}|'
    return s
if __name__=='__main__':
    A=[]
    for f in ('xau','jpy','nas','pre','nasict','spxict','fx_uj','smc_xau','smc_nas','smc_spx'):
        d=rd2(f);A.append(d);print('##',f,ln(d))
        for v in ('SMC','ICT'):
            z=d[d.lean==v]
            if len(z)>20: print('   nhan',v,ln(z))
        if len(d)>400:
            for c in 'SI':
                for a,b in ((0,1),(2,2),(3,5)): z=d[(d[c]>=a)&(d[c]<=b)];print(f'   {c} {a}-{b}',ln(z)) if len(z)>40 else 0
            for nm,c in (('S','smc'),('I','ict')):
                for i in range(5):
                    m=((d[c].values>>i)&1)==1
                    if 40<m.sum()<len(d)-40: print(f'     {nm}{i+1} co ',ln(d[m]),' khong',ln(d[~m]))
    pd.concat(A).to_pickle('lean.pkl')

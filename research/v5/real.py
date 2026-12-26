import pandas as pd,numpy as np,pickle
d=pd.read_pickle('../rpt2/all.pkl').sort_values('tin').reset_index(drop=True)
PR={'xau':(.082,3.10,1.),'jpy':(.039,1.90,.8),'nas':(.065,.90,.9),'spx':(.105,1.56,.9)}
CT={'xau':100.,'jpy':None,'nas':1.,'spx':1.};MN={'xau':.01,'jpy':.01,'nas':.05,'spx':.05}
MN={k:d[d.k==k].v.min() for k in PR};print('lot nhỏ nhất thấy trong báo cáo',MN)
d['u']=[r.rk*(CT[r.k] if CT[r.k] else 100000/r.e) for r in d.itertuples()]
# kiểm: usd = R*v*u
print((d.usd/(d.R*d.v*d.u)).groupby(d.k).median())
mnl={'xau':.01,'jpy':.01,'nas':.05,'spx':.05}
ev=sorted([(t,1,i) for i,t in enumerate(d.tin)]+[(max(t,d.tin[i]+pd.Timedelta(seconds=1)),0,i) for i,t in enumerate(d.tout)])
def go(rule,par,cap0=10000.,lock=True):
    B=cap0;pk=B;mdd=0;low=0;op={};S={k:[0,0,0] for k in PR};n=0;skip=0;F=.92*cap0;C=[];dayS={}
    for t,typ,i in ev:
        r=d.iloc[i]
        if typ==1:
            if lock and B<=F: skip+=1;continue
            if rule=='fix': p=par;lim=max(.75,par)
            else:
                mu0,m20,co=PR[r.k];s=S[r.k];n0=m20/mu0**2;mu=(n0*mu0+s[0])/(n0+s[2]);m2=(n0*m20+s[1])/(n0+s[2]);bank=max(0,min(.08*B,B-F));p=min(par*100*max(0,mu/m2)*co*bank/B,.5);lim=.5*bank/(.08*B)
            lot=np.floor(B*p/100/r.u/.01+1e-9)*.01
            if lot<mnl[r.k]:
                if mnl[r.k]*r.u<=B*lim/100: lot=mnl[r.k]
                else: skip+=1;continue
            op[i]=lot*r.u;n+=1
        elif i in op: B+=op.pop(i)*r.R;s=S[r.k];s[0]+=r.R;s[1]+=r.R**2;s[2]+=1;pk=max(pk,B);mdd=max(mdd,1-B/pk);low=min(low,B/cap0-1);C.append((t,B))
    return dict(ret=round(B/cap0-1,4),dd=round(mdd,4),low=round(low,4),n=n,skip=skip)
O={}
for nm,a in (('1% (như bạn chạy)',('fix',1.)),('0,5%',('fix',.5)),('0,25%',('fix',.25)),('Kelly 1',('kel',1.)),('Kelly 0,5',('kel',.5))):
    for c in (10000.,100000.): O[nm,c]=go(*a,c);print(nm,c,O[nm,c])
print('1% không khóa',go('fix',1.,10000.,False))
pickle.dump(O,open('real.pkl','wb'))

import sys;sys.path.insert(0,'/home/claude/data/ea2')
import pickle,numpy as np,pandas as pd
P_='/home/claude/data/ea2/';t=pd.read_pickle(P_+'tr10.pkl');K=['Vàng phá vùng Á','USDJPY phá vùng Á','NAS100 vùng nhiễu','NAS100 trước giờ mở cửa','NAS100 ICT 10h','SP500 ICT 10h','USDJPY giờ chốt Tokyo','EURJPY giờ chốt Tokyo','GBPJPY giờ chốt Tokyo','Vàng SMC','NAS100 SMC','SP500 SMC (chỉ mua)']
import json;_j=json.load(open(P_+'smcprior.json'));_f=lambda a:tuple(float(_j[a+x]) for x in ('MU','M2','CO'))
PR={K[0]:(.078,2.70,1.),K[1]:(.040,1.85,.8),K[2]:(.066,.83,.9),K[3]:(.052,1.72,.7),K[4]:(.070,1.66,.8),K[5]:(.105,1.81,.9),K[6]:(.058,1.06,.9),K[7]:(.059,1.21,.6),K[8]:(.050,1.13,.5),K[9]:_f('XA'),K[10]:_f('NA'),K[11]:_f('SP')}
t=t[t.model.isin(K)].copy();t['tin']=pd.to_datetime(t.tin,format='%Y.%m.%d %H:%M')
# USD rủi ro của lot nhỏ nhất theo giá hiện nay: SL% x giá x hợp đồng
src={K[0]:('xau_m3',None,100,.01),K[1]:('jpy_m3',1.,100000,.01),K[2]:('nas_m3',None,1,.05),K[3]:('nas_m3',None,1,.05),K[4]:('nas_m3',None,1,.05),K[5]:('spx_m3',None,1,.05),K[6]:('usdjpy_m1',1.,100000,.01),K[7]:('eurjpy_m1',1.14,100000,.01),K[8]:('gbpjpy_m1',1.33,100000,.01),K[9]:('xau_m3',None,100,.01),K[10]:('nas_m3',None,1,.05),K[11]:('spx_m3',None,1,.05)}
L=[];PX={}
for m in K:
    f,fx,c,mn=src[m]
    if f not in PX: PX[f]=pd.read_csv(P_+f+'.csv',header=None,usecols=[0,4],names=['t','c'])
    s=PX[f];q=t[t.model==m].copy();tt=((q.ny.dt.tz_localize('America/New_York',ambiguous='NaT',nonexistent='NaT').dt.tz_convert('UTC').dt.tz_localize(None)-pd.Timestamp('1970-01-01'))/pd.Timedelta(seconds=1)).fillna(0).values
    pr=s.c.values[np.maximum(np.searchsorted(s.t.values,tt)-1,0)];now=fx or s.c.values[-1];q['usd1']=q.risk/pr*now*c;q['mn']=mn;L.append(q)
a=pd.concat(L).sort_values('tin').reset_index(drop=True)
a['out']=a.out.where(a.out>a.tin,a.tin+pd.Timedelta(seconds=30))   # dính SL ngay trong phút vào: thoát phải xếp sau vào
print('lệnh vào ra cùng phút',(a.out-a.tin<pd.Timedelta(minutes=1)).groupby(a.model).sum().to_dict())
ev=sorted([(x,1,i) for i,x in enumerate(a.tin)]+[(x,0,i) for i,x in enumerate(a.out)]);ET=np.array([e[0].value for e in ev]);EK=[e[1] for e in ev];EI=[e[2] for e in ev]
R=a.R.values;U=a.usd1.values;MN=a.mn.values;MO=a.model.values
def run(rule,par,cap0=100000,start=None,end=None,floor=.08,models=None,minlot=True,cap=.5,opn=1.5,n0=200,maxmin=.75,shrink=1.,lock=True):
    i0=np.searchsorted(ET,pd.Timestamp(start).value) if start else 0;i1=np.searchsorted(ET,pd.Timestamp(end).value) if end else len(ET)
    B=cap0;pk=B;mdd=0;low=0;op={};S={m:[0.,0.,0] for m in K};n=0;skip=0;F=cap0*(1-floor);eq=[];rk=[];sk={}
    for e in range(i0,i1):
        i=EI[e];m=MO[i]
        if models and m not in models: continue
        if EK[e]==1:
            if lock and B<=F: continue
            if rule=='fix': pct=par;lim=maxmin
            else:
                mu0,m20,co=PR[m];s=S[m];mu=(n0*mu0*shrink+s[0])/(n0+s[2]);m2=(n0*m20+s[1])/(n0+s[2]);f=max(0,mu/m2);one=100*f*co*(max(0,B-F) if rule=='kel' else B)/B;pct=min(par*one,cap);lim=min(maxmin,2*one)
            if pct<=0: S[m][0]+=R[i];S[m][1]+=R[i]**2;S[m][2]+=1;skip+=1;continue
            if sum(op.values())/B*100+pct>opn and rule!='fix': skip+=1;sk[m]=sk.get(m,0)+1;continue
            risk=B*pct/100
            if minlot:
                lot=np.floor(risk/U[i]/.01+1e-9)*.01
                if lot<MN[i]:
                    if MN[i]*U[i]<=B*lim/100: lot=MN[i]
                    else: skip+=1;sk[m]=sk.get(m,0)+1;continue
                risk=lot*U[i]
            op[i]=risk;n+=1;rk.append(risk/B*100)
        elif i in op:
            r=op.pop(i);B+=r*R[i];S[m][0]+=R[i];S[m][1]+=R[i]**2;S[m][2]+=1;pk=max(pk,B);mdd=max(mdd,1-B/pk);low=min(low,B/cap0-1);eq.append(B)
    return dict(ret=B/cap0-1,dd=mdd,low=low,n=n,skip=skip,rk=np.mean(rk) if rk else 0,sk=sk)
RULES=(('Cố định 0,25%','fix',.25),('Cố định 0,5%','fix',.5),('Cố định 1% (mức bạn vừa chạy)','fix',1.),('Kelly 0,5','kel',.5),('Kelly 0,75 (mặc định)','kel',.75),('Kelly 1','kel',1.))
if __name__=='__main__':
    O={};st=pd.date_range('2011-01-01','2025-11-01',freq='MS')
    for cap0 in (100000,10000):
        for nm,r,p in RULES:
            x=[run(r,p,cap0,s,s+pd.DateOffset(years=1)) for s in st];ret=np.array([z['ret'] for z in x]);d=np.array([z['dd'] for z in x]);lo=np.array([z['low'] for z in x])
            O[cap0,nm]=dict(med=np.median(ret),p5=np.percentile(ret,5),mn=ret.min(),ddm=np.median(d),dd95=np.percentile(d,95),hit=(lo<=-.08+1e-9).mean(),neg=(ret<0).mean(),n=np.mean([z['n'] for z in x]),skip=np.mean([z['skip'] for z in x]),rk=np.mean([z['rk'] for z in x]))
            z=O[cap0,nm];print(f"{cap0:6d} {nm:32s} năm giữa {z['med']:+.1%} xấu 5% {z['p5']:+.1%} tệ nhất {z['mn']:+.1%} DD giữa {z['ddm']:.1%} 95% {z['dd95']:.1%} chạm -8% {z['hit']:.0%} năm âm {z['neg']:.0%} | {z['n']:.0f} lệnh/năm bỏ {z['skip']:.0f} rủi ro TB {z['rk']:.2f}%")
    pickle.dump(O,open(P_+'kelport.pkl','wb'))
    for cap0 in (2500,5000,10000,25000,100000): z=run('kel',.75,cap0,'2025-11-13','2026-11-13');y=run('fix',.25,cap0,'2025-11-13','2026-11-13');w=run('fix',1.,cap0,'2025-11-13','2026-11-13');print(cap0,'12 tháng gần nhất Kelly',{k:(round(v,3) if not isinstance(v,dict) else {a[:12]:b for a,b in v.items()}) for k,v in z.items()},'| 0,25%:',round(y['ret'],3),round(y['dd'],3),y['n'],'| 1%:',round(w['ret'],3),round(w['dd'],3))

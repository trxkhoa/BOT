from kelport10 import *
def run2(par,cap0=100000,start=None,end=None,L=.08,learn='auto',grow=True,minrule='cap',cap=.5,opn=1.5,maxmin=.75,edge=1.,models=None,full=False,rnd=None):
    i0=np.searchsorted(ET,pd.Timestamp(start).value) if start else 0;i1=np.searchsorted(ET,pd.Timestamp(end).value) if end else len(ET)
    B=cap0;pk=B;mdd=0;low=0;op={};S={m:[0.,0.,0] for m in K};n=0;sk={};F=cap0*(1-L);rk=[];tot=0;pct_m={m:[] for m in K}
    for e in range(i0,i1):
        i=EI[e];m=MO[i]
        if models and m not in models: continue
        r_=R[i] if edge==1 else R[i]-MU[m]*(1-edge)
        if EK[e]==1:
            tot+=1
            if B<=F: sk['khóa']=sk.get('khóa',0)+1;continue
            mu0,m20,co=PR[m];s=S[m];n0=(m20/mu0**2 if learn=='auto' else learn) if learn else 1e18
            mu=(n0*mu0+s[0])/(n0+s[2]);m2=(n0*m20+s[1])/(n0+s[2]);f=max(0,mu/m2)
            bank=max(0,B-F);bank=bank if grow else min(bank,L*B);one=100*f*co*bank/B;pct=min(par*one,cap)
            lim=min(maxmin,2*one) if minrule=='2k' else min(maxmin,cap*min(1,bank/(L*B)))
            if pct<=0: S[m][0]+=r_;S[m][1]+=r_**2;S[m][2]+=1;sk['K0 '+m[:9]]=sk.get('K0 '+m[:9],0)+1;continue
            if opn and sum(op.values())/B*100+pct>opn: sk['tổng']=sk.get('tổng',0)+1;continue
            lot=np.floor(B*pct/100/U[i]/.01+1e-9)*.01
            if lot<MN[i]:
                if MN[i]*U[i]<=B*lim/100: lot=MN[i]
                else: sk['lot '+m[:9]]=sk.get('lot '+m[:9],0)+1;continue
            op[i]=lot*U[i];n+=1;rk.append(op[i]/B*100);pct_m[m].append(op[i]/B*100)
        elif i in op:
            B+=op.pop(i)*r_;S[m][0]+=r_;S[m][1]+=r_**2;S[m][2]+=1;pk=max(pk,B);mdd=max(mdd,1-B/pk);low=min(low,B/cap0-1)
    return dict(ret=B/cap0-1,dd=mdd,low=low,n=n,tot=tot,rk=np.mean(rk) if rk else 0,sk=sk,pm={m[:12]:round(np.mean(v),2) for m,v in pct_m.items() if v})
MU={m:t[t.model==m].R.mean() for m in K}
def summ(nm,fn,st=pd.date_range('2011-01-01','2025-11-01',freq='MS')):
    x=[fn(s,s+pd.DateOffset(years=1)) for s in st];ret=np.array([z['ret'] for z in x]);d=np.array([z['dd'] for z in x]);lo=np.array([z['low'] for z in x])
    r=dict(med=np.median(ret),p5=np.percentile(ret,5),mn=ret.min(),ddm=np.median(d),dd95=np.percentile(d,95),hit=(lo<=-.08+1e-9).mean(),neg=(ret<0).mean(),n=np.mean([z['n'] for z in x]))
    print(f"{nm:46s} giữa {r['med']:+.1%} 5% {r['p5']:+.1%} tệ {r['mn']:+.1%} DD {r['ddm']:.1%}/{r['dd95']:.1%} chạm-8 {r['hit']:.0%} âm {r['neg']:.0%} {r['n']:.0f} lệnh");return r
if __name__=='__main__':
    for cap0 in (100000,10000):
        print('##',cap0)
        for lab,kw in (('200, tăng theo lãi, lot 2k',dict(learn=200,minrule='2k')),('tự động, tăng, lot 2k',dict(minrule='2k')),('tự động, tăng, lot trần',dict()),('không học, tăng',dict(learn=None)),('tự động, KHÔNG tăng quá mức đầu',dict(grow=False))):
            for par in (.75,1.): summ(f'K{par} {lab}',lambda s,e:run2(par,cap0,s,e,**kw))
    print('## lợi thế thật chỉ còn một nửa / bằng 0 (100.000)')
    for ed in (.5,0):
        for lab,kw in (('tự động, tăng',dict()),('tự động, không tăng',dict(grow=False))): summ(f'lợi thế {ed:.0%} K0.75 {lab}',lambda s,e:run2(.75,100000,s,e,edge=ed,**kw))

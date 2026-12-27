from q2 import *
def liq(P,d,risk,m,k,proj,cls='DWH'):
    """1: mức xa nhất trong tầm k biên độ ngày và cách ít nhất m R; 2: mức gần nhất ngoài tầm đó; 3: mốc chiếu"""
    a,ma=reach(P,d,risk,cls,m,k,np.nan);b,mb=pick(P,d,risk,cls,m);b=b.copy()
    src=np.where(~ma,1,np.where(~mb,2,3));return np.where(~ma,a,np.where(~mb,b,proj)),src
if __name__=='__main__':
    A={};L=[(m,k) for m in (1.5,2,2.5,3,4) for k in (.75,1,1.25,1.5)]
    for nm in list(NOW):
        for q in [nm]+([OA[nm]] if nm in OA else []):
            NOW.setdefault(q,NOW[nm]);d,s,bp,em,t,S,T=get(q);sl=S[NOW[q][0]];d,s,bp,em,t,sl,tp,risk=setup(q);t0=day_end(d,s) if 'nhiễu' in q else t;P=pools(d,s);TP={'v5.30':tp};SR={}
            for m,k in L:
                x,sr=liq(P,d,risk,m,k,tp);TP[f'{m:g}R/{k:g}']=x;SR[f'{m:g}R/{k:g}']=sr
                y=np.where(sr==3,tp,x);
            r,h,n=eng(s,d,{'x':sl},TP,bp,em=em,be={'yên':(0,0)},tend=t0);rm,hm,_=eng(s,d,{'x':sl},TP,bp,em=em,be={'v5.30':BE[NOW[q][1]]},tend=t)
            A[q]=dict(d=d.drop(columns='lad'),risk=risk,TP=TP,SR=SR,r=r[:,0,0],h=h[:,0,0].astype('i1'),rm=rm[:,0,0],hm=hm[:,0,0].astype('i1'),n=n,s=s)
    pickle.dump(A,open('q3.pkl','wb'));base=[x for x in A if 'Oanda' not in x];n=A[base[0]]['n']
    G=lambda key,ns,k,f:(sum(max(tst(A[x][key][:,n.index(k)][f(A[x]['d'].y.values)]),0)**2 for x in ns))**.5
    ALL=lambda y:y>0;oa=[x for x in A if 'Oanda' in x]
    print('%-10s'%'quy tắc','yên: t gộp 10-18 19-26 Oanda | dời SL: t gộp 19-26 Oanda | chạm TP | nguồn 1/2/3')
    for k in ['Không TP','v5.30']+[f'{m:g}R/{q:g}' for m,q in L]:
        i=n.index(k);nn=sum(len(A[x]['d']) for x in base);hit=sum((A[x]['h'][:,i]==3).sum() for x in base)/nn;sr=[sum((A[x]['SR'][k]==z).sum() for x in base)/nn for z in (1,2,3)] if k in A[base[0]]['SR'] else []
        print('%-10s'%k,'%6.2f %6.2f %6.2f %6.2f | %6.2f %6.2f %6.2f | %4.1f%% |'%(G('r',base,k,ALL),G('r',base,k,lambda y:y<=2018),G('r',base,k,lambda y:y>=2019),G('r',oa,k,ALL),G('rm',base,k,ALL),G('rm',base,k,lambda y:y>=2019),G('rm',oa,k,ALL),100*hit),' '.join('%2.0f%%'%(100*x) for x in sr))
    k='3R/1';i=n.index(k);j=n.index('v5.30')
    for x in A:
        a=A[x];y=a['d'].y.values;z=a['r'][:,i];w=a['r'][:,j];v=a['rm'][:,j];sr=a['SR'][k];rr=abs(a['TP'][k]-a['d'].plan)/a['risk']
        print('%-34s n%5d RR giữa %4.1f chạm TP %4.1f%% thắng %2.0f%% | thanh khoản %+.3f t%5.2f 19+ %5.2f | mốc 5.30 để yên %+.3f t%5.2f | 5.30 %+.3f t%5.2f | nguồn'%(x,len(z),np.median(rr),100*(a['h'][:,i]==3).mean(),100*(z>.02).mean(),z.mean(),tst(z),tst(z[y>=2019]),w.mean(),tst(w),v.mean(),tst(v)),' '.join('%2.0f%%(%+.2f)'%(100*(sr==q).mean(),z[sr==q].mean() if (sr==q).any() else 0) for q in (1,2,3)))

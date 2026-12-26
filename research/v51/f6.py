# giữ nhiều ngày: Donchian và động lượng theo ngày, tính R theo SL ban đầu, có phí spread + swap giả định
from f1 import *
def daily_(s):
    a=np.fromfile(s+'.bin',dtype=DT);g=pd.DataFrame(a).groupby('sid');D=g.agg(o=('o','first'),h=('h','max'),l=('l','min'),c=('c','last'),n=('c','size'));D=D[D.n>300];D['y']=pd.to_datetime(D.index,unit='D').year;return D.reset_index()
def don(D,N,M,k,bp,swap=.3,H=0,tr=0):
    o,h,l,c,y=[D[x].values for x in ('o','h','l','c','y')];pc=np.r_[o[0],c[:-1]];tr_=np.maximum(h,pc)-np.minimum(l,pc);A=pd.Series(tr_).rolling(20).mean().shift(1).values;hh=pd.Series(h).rolling(N).max().shift(1).values;ll=pd.Series(l).rolling(N).min().shift(1).values;xh=pd.Series(h).rolling(M).max().shift(1).values;xl=pd.Series(l).rolling(M).min().shift(1).values
    pos=0;T=[]
    for i in range(N+21,len(o)):
        if pos:
            st=max(sl,xl[i]) if pos>0 else min(sl,xh[i]);hit=(l[i]<=st) if pos>0 else (h[i]>=st)
            if hit or (H and i-i0>=H):
                px=(min(st,o[i]) if pos>0 else max(st,o[i])) if hit else o[i];T.append((y[i0],i0,i,pos,(pos*(px-en)-en*(bp+1)/1e4-en*swap/1e4*(i-i0))/rk));pos=0
                continue
        if not pos:
            u=h[i]>hh[i];d=l[i]<ll[i]
            if u and not d: pos=1;en=max(o[i],hh[i])
            elif d and not u: pos=-1;en=min(o[i],ll[i])
            if pos: rk=k*A[i];sl=en-pos*rk;i0=i
            if pos and ((pos>0 and l[i]<=sl) or (pos<0 and h[i]>=sl)): T.append((y[i],i,i,pos,-1-en*(bp+1)/1e4/rk));pos=0
    return pd.DataFrame(T,columns=['y','i0','i1','dir','rt'])
if __name__=='__main__':
    for N,M,k in ((20,10,2),(55,20,2),(10,5,1.5),(5,3,1)):
        print(f'== Donchian {N}/{M}, SL {k} ATR');L=[]
        for s,c in C_.items():
            d=don(daily_(s),N,M,k,c);d['s']=s;L.append(d);print(f'{NMF[s]:7s}',g(d))
        a=pd.concat(L);print('GỘP',g(a),'| cặp JPY',g(a[a.s.isin(['uj','ej','gj','cj','aj'])]),'| USD',g(a[a.s.isin(['eu','gu','au','uc','uca'])]))

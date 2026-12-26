from m3 import *
def per(x,y,P=((2005,2009),(2010,2018),(2019,2022),(2023,2025),(2026,2026))): return ' '.join(f'{x[(y>=a)&(y<=b)].mean():+.3f}({((y>=a)&(y<=b)).sum()})' if ((y>=a)&(y<=b)).sum()>10 else '   -   ' for a,b in P)
if __name__=='__main__':
    print('== khoảng trống mở cửa: thuận / ngược')
    for s,bp in (('nas',.5),('vnas',.5),('vfnq',.5),('spx',.7),('vspx',.7),('vrut',1),('rnas',0),('rn11',0)):
        try: d,F=feat(s,bp=bp)
        except Exception as e: print(s,e);continue
        m=(d.o-d.pc)*d.dir>0;a,b=d[m],d[~m];t=(a.rt.mean()-b.rt.mean())/np.sqrt(a.rt.var()/len(a)+b.rt.var()/len(b));print(f'{s:5s} thuận {a.rt.mean():+.3f}',per(a.rt.values,a.y.values),'| ngược %+.3f'%b.rt.mean(),per(b.rt.values,b.y.values),'| t chênh %.1f'%t)
    d,F=feat('nas');
    print('== theo cỡ khoảng trống (ATR), nas');z=pd.cut((d.o-d.pc)*d.dir/d.atr,[-9,-.3,-.15,-.05,0,.05,.15,.3,.5,9]);print(d.groupby(z,observed=True).rt.agg(['size','mean','sum']).round(3).T.to_string())
    # lệnh MT5 thật
    T=pd.read_pickle('/home/claude/data/rpt/T.pkl');a,v=bars('nas');A=pd.DataFrame({k:np.asarray(a[k]) for k in ('o','c','sid','mod')});r=A[(A['mod']>=570)&(A['mod']<960)].groupby('sid');G=pd.DataFrame(dict(o=r.o.first(),pc=r.c.last().shift(1)));G.index=pd.to_datetime(G.index,unit='D');print(G.index[-3:])
    for off in (0,1,-1):
        g=G.copy();g.index=g.index+pd.Timedelta(days=off);x=T.join(g,on='day');print('off',off,'khop',x.o.notna().sum())

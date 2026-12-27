import pandas as pd,numpy as np
pd.set_option('display.width',250);pd.set_option('display.max_rows',500)
G=pd.read_pickle('s2.pkl')
for k in range(4): G[f't{k}']=G[f'm{k}']/G[f'sd{k}']*np.sqrt(G[f'n{k}'])
G['N']=G.n1+G.n2+G.n3;G['M']=(G.n1*G.m1.fillna(0)+G.n2*G.m2.fillna(0)+G.n3*G.m3.fillna(0))/G.N;G['T']=G.M/((G.sd1+G.sd2+G.sd3)/3)*np.sqrt(G.N)
G['mo']=(G.n2*G.m2+G.n3*G.m3)/(G.n2+G.n3)
G.to_pickle('s2b.pkl')
for s,g in G.groupby('s'):
    g=g[g.n1>=150];a=g[(g.t1>2.)];print(f"{s:5s} {len(g):7d} duong {(g.M>0).mean():.1%} Tmax {g['T'].max():.2f} | t1>2: {len(a):5d} ({len(a)/len(g):.2%}) sau {a.mo.mean():+.3f} duong {(a.mo>0).mean():.0%} | ca 3 >0.03: {((g.m1>.03)&(g.m2>.03)&(g.m3>.03)).mean():.2%}")
for s in ('xau','rxau','nas','rnas','spx','eu','neu1'):
    g=G[(G.s==s)&(G.n1>=150)]
    p=g.groupby('c').agg(n=('M','size'),duong=('M',lambda x:(x>0).mean()),M=('M','mean'),T=('T','max'),all3=('m1',lambda x:0));p['all3']=g.assign(z=(g.m1>.02)&(g.m2>.02)&(g.m3>.02)).groupby('c').z.mean();print('##',s);print(p.round(3).T.to_string())

import pandas as pd,numpy as np
G=pd.read_pickle('s1.pkl');G=G[G.ex!='r1']
for k in range(1,4): G[f't{k}']=G[f'm{k}']/G[f'sd{k}']*np.sqrt(G[f'n{k}'])
G['N']=G.n1+G.n2+G.n3;G['M']=(G.n1*G.m1.fillna(0)+G.n2*G.m2.fillna(0)+G.n3*G.m3.fillna(0))/G.N;G['Td']=G.t1
G['T']=G.M/((G.sd1+G.sd2+G.sd3)/3)*np.sqrt(G.N)
print('tong quan: so cach (n1>=150), % lai, T cao nhat, chon Td>2.5: so, TB sau 2019, % duong')
for s,g in G.groupby('s'):
    g=g[g.n1>=150];a=g[g.Td>2.5];o=(a.n2*a.m2+a.n3*a.m3)/(a.n2+a.n3);print(f"{s:5s} {len(g):7d} duong {(g.M>0).mean():.1%} Tmax {g['T'].max():.2f} | chon {len(a):5d} ({len(a)/len(g):.1%}) sau {o.mean():+.3f} duong {(o>0).mean():.0%}")
    for md,h in g.groupby('mode'): 
        a=h[h.Td>2.5];o=(a.n2*a.m2+a.n3*a.m3)/(a.n2+a.n3);print(f"   m{md} {len(h):6d} duong {(h.M>0).mean():.1%} Tmax {h['T'].max():.2f} chon {len(a):4d} sau {o.mean():+.3f} duong {(o>0).mean():.0%}")
G.to_pickle('s1b.pkl')

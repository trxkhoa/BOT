import pandas as pd,numpy as np
K=['r0','r1','mode','sl','flat'];S=['uj','ej','gj','cj','aj','eu','gu','au','eg','uc','uca','xau'];NL=['nuj0','nuj1','neu0','neu1','ngj0','ngj1']
def load(s,z=0):
    d=pd.read_csv(f'/tmp/sc{"0" if z else ""}_{s}.csv');L=[]
    for x in ('t','2'):
        g=d.assign(ex='rt' if x=='t' else 'r2',m=d['m'+x],s=d['s'+x])[K+['ex','per','n','m','s']];L.append(g)
    d=pd.concat(L);w=d.pivot_table(index=K+['ex'],columns='per',values=['n','m','s']);o=pd.DataFrame(index=w.index)
    for p in range(4): 
        if ('n',p) in w: o[f'n{p}'],o[f'm{p}'],o[f's{p}']=w['n',p].fillna(0),w['m',p],w['s',p]
        else: o[f'n{p}'],o[f'm{p}'],o[f's{p}']=0.,np.nan,np.nan
    def comb(ps):
        N=sum(o[f'n{p}'] for p in ps);M=sum((o[f'n{p}']*o[f'm{p}'].fillna(0)) for p in ps)/N;V=sum(o[f'n{p}']*(o[f's{p}'].fillna(0)**2+o[f'm{p}'].fillna(0)**2) for p in ps)/N-M**2;return N,M,M/np.sqrt(V/N)
    o['N'],o['M'],o['T']=comb([0,1,2,3]);o['Nd'],o['Md'],o['Td']=comb([1]);o['No'],o['Mo'],o['To']=comb([0,2,3]);o['Nr'],o['Mr'],o['Tr']=comb([2,3]);return o
if __name__=='__main__':
    pd.options.display.width=250
    for s in S+NL:
        o=load(s);sel=o[(o.Td>2.5)&(o.Nd>=300)]
        print(f"{s:5s} cấu hình {len(o)} | t lớn nhất cả kỳ {o['T'].max():.1f} | tỉ lệ dương sau phí {(o.M>0).mean():.0%} | chọn t>2,5 ở 2010-18: {len(sel):3d}, ngoài kỳ TB {sel.Mo.mean() if len(sel) else np.nan:+.3f}, dương {(sel.Mo>0).mean() if len(sel) else np.nan:.0%}, 2019+ {sel.Mr.mean() if len(sel) else np.nan:+.3f}")
    for s in S:
        o=load(s);q=o[(o.Td>1.8)&(o.To>1.8)&(o.Mr>0)&(o.m3>0)&(o.N>800)].sort_values('T',ascending=False).head(12)
        if len(q): print('\n##',s);print(q[['N','M','T','m0','m1','m2','m3','Tr']].round(3).to_string())

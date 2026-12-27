from L import *
P4=((2005,2009),(2010,2018),(2019,2022),(2023,2026))
def l4(d,c='r2'):
    x=d[c].dropna();n,m,t=st(x.values,d.sid.values[d[c].notna()]);s=f'{n:5d} {m:+.3f} t{t:+4.1f} |'
    for a,b in P4:
        z=d[(d.y>=a)&(d.y<=b)][c].dropna();s+=f'{len(z):5d} {z.mean() if len(z)>=15 else np.nan:+.3f}|'
    return s
def base(s,tf,sw,**k):
    d=run(s,tf,sw,**k);return d[(d.rbp>=10*BP[s])&(d.radr<1.5)]
def W(d,a,b): return d[(d['mod']>=a)&(d['mod']<b)]
if __name__=='__main__':
    for s in ('spx','vspx','nas','vnas','vrut','dax','rspx' if os.path.exists('../ict/rspx.bin') else 'rnas'):
        for tf in (5,15,30):
            for sw in (2,3,5):
                d=base(s,tf,sw);q=W(d[(d.swp==1)],570,690)
                print(s,tf,sw,'FVG2R',l4(q[q['mode']==3]),'| rL',l4(q[q['mode']==3],'rL'),'| OB2R',l4(q[q['mode']==1]))

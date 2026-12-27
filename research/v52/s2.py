from ctx import *
CX={'-':None,'ab':('ab',1),'ab-':('ab',-9),'xa+':('xa',1),'xa-':('xa',-1),'xa0':('xa',0),'xo+':('xo',1),'xo-':('xo',-1),'xp+':('xp',1),'xp-':('xp',-1),'xd+':('xd',1),'xd-':('xd',-1),'xm+':('xm',1),'xm-':('xm',-1),'x9+':('x9',1),'x9-':('x9',-1),'xc+':('xc',1),'xc-':('xc',-1)}
FL={'all':lambda d:np.ones(len(d),bool),'swp':lambda d:d.swp.values==1,'fvg':lambda d:d.fvg.values>0,'choch':lambda d:d.typ.values==1,'bos':lambda d:d.typ.values==0,'t60':lambda d:d.t60.values>0,'t240':lambda d:d.t240.values>0,'tD':lambda d:d.tD.values>0,'t240-':lambda d:d.t240.values<0,'disc':lambda d:d.pos.values<.5}
TW={'any':(1080,930+1440),'asia':(1200,1440),'ldn':(1440+0,1440+300),'ldnny':(1440+120,1440+660),'ny':(1440+420,1440+660),'nyam':(1440+570,1440+690),'pm':(1440+720,1440+920)}
def job(j):
    s,tf,sw=j;d=add(base(s,tf,sw),s);d=d.sort_values('t',kind='stable');mm=np.where(d['mod']<1080,d['mod']+1440,d['mod']);d['mm']=mm;d=d[d.mm<1440+930];out=[]
    for md in range(10):
        q=d[d['mode']==md]
        if len(q)<100: continue
        R=q[['r2','r3','rE']].values;sid=q.sid.values;y=q.y.values
        for cn,cv in CX.items():
            m1=np.ones(len(q),bool) if cv is None else (q[cv[0]].values==cv[1])
            if m1.sum()<200: continue
            for fn,ff in FL.items():
                m2=m1&ff(q)
                if m2.sum()<200: continue
                for tn,(a,b) in TW.items():
                    m=np.flatnonzero(m2&(q.mm.values>=a)&(q.mm.values<b))
                    if len(m)<200: continue
                    _,fi=np.unique(sid[m],return_index=True);m=m[fi]
                    if len(m)<200: continue
                    pp=np.searchsorted([2010,2019,2023],y[m],side='right')
                    for ei,en in enumerate(('r2','r3','rE')):
                        x=R[m,ei];row=[s,tf,sw,md,cn,fn,tn,en]
                        for k in range(4):
                            z=x[pp==k];row+=[len(z),z.mean() if len(z)>=20 else np.nan,z.std() if len(z)>=20 else np.nan]
                        out.append(row)
    f=f'/tmp/s_{s}_{tf}_{sw}_'
    for g in __import__('glob').glob(f+'*'): os.remove(g)
    return out
if __name__=='__main__':
    from multiprocessing import Pool
    S=['xau','rxau','nas','rnas','spx','eu','neu1'];J=[(s,tf,sw) for s in S for tf in (3,5,15,30,60) for sw in (2,3,5)]
    for s in S: ctx(s)

    with Pool(2,maxtasksperchild=4) as p: R=p.map(job,J,chunksize=1)
    G=pd.DataFrame(sum(R,[]),columns=['s','tf','sw','mode','c','f','w','ex']+[f'{a}{k}' for k in range(4) for a in ('n','m','sd')]);G.to_pickle('s2.pkl');print(len(G))

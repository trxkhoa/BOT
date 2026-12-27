from L import *
S=['xau','nas','spx','eu','rxau','rnas','neu1'];J=[(s,tf,sw) for s in S for tf in (1,3,5,15,30,60) for sw in (2,3,5,10)]
FL={'all':lambda d:np.ones(len(d),bool),'bos':lambda d:d.typ==0,'choch':lambda d:d.typ==1,'sweep':lambda d:d.swp==1,'choch+sweep':lambda d:(d.typ==1)&(d.swp==1),'fvg':lambda d:d.fvg>0,'disc':lambda d:d.pos<.5,'t60':lambda d:d.t60>0,'t240':lambda d:d.t240>0,'tD':lambda d:d.tD>0,'t240+tD':lambda d:(d.t240>0)&(d.tD>0),'t60-':lambda d:d.t60<0,'t240-':lambda d:d.t240<0,
 'big':lambda d:d.big>1.,'eq':lambda d:d['eq']==1,'full':lambda d:(d.fvg>0)&(d.t240>0)&(d.swp==1),'full2':lambda d:(d.fvg>0)&(d.t60>0)&(d.t240>0)}
TW={'any':(0,1440),'asia':(1080,1440),'ldn':(120,300),'ny':(420,660),'nyam':(570,690),'pm':(780,925),'pre':(300,570)}
def job(j):
    s,tf,sw=j;out=[]
    d=run(s,tf,sw);d=d[(d.rbp>=(10*BP[s]))&(d.radr<1.5)]
    ps=np.searchsorted([2010,2019,2023],d.y.values,side='right')
    for md in range(10):
        q=d[d['mode']==md]
        if len(q)<100: continue
        pq=np.searchsorted([2010,2019,2023],q.y.values,side='right');R=q[['r1','r2','r3','r5','rE','rL']].values
        for fn,ff in FL.items():
            m0=ff(q).values if fn!='all' else np.ones(len(q),bool)
            for tn,(a,b) in TW.items():
                m=m0&(q['mod'].values>=a)&(q['mod'].values<b)
                if m.sum()<150: continue
                X=R[m];pp=pq[m];sid=q.sid.values[m]
                for ei,en in enumerate(('r1','r2','r3','r5','rE','rL')):
                    x=X[:,ei];ok=~np.isnan(x)
                    row=[s,tf,sw,md,fn,tn,en]
                    for k in range(4):
                        z=ok&(pp==k);nn=z.sum();row+=[nn,x[z].mean() if nn>=20 else np.nan,x[z].std() if nn>=20 else np.nan]
                    out.append(row)
    os.remove(f'/tmp/s_{s}_{tf}_{sw}_{BP[s]}_0.5_{ {1:120,3:120,5:96,15:96,30:48,60:48}[tf]}_{ {1:1,3:1,5:1,15:1,30:3,60:3}[tf]}_0_0.bin')
    return out
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(2) as p: R=p.map(job,J,chunksize=1)
    G=pd.DataFrame(sum(R,[]),columns=['s','tf','sw','mode','f','w','ex']+[f'{a}{k}' for k in range(4) for a in ('n','m','sd')]);G.to_pickle('s1.pkl');print(len(G))

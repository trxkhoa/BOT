import sys;sys.path.insert(0,'/home/claude/data/ea2')
from final10 import *
M={0:('Theo phương pháp, có dời SL','v53','tr11_0.pkl'),1:('Đặt rồi để yên','v54','tr11_1.pkl'),2:('Thanh khoản, có dời SL','v54m','tr11_2.pkl')}
def loadall(dr,F=F10):
    R={}
    for f,n,s in F:
        d=load(dr+'/'+f,n,s);d=d[d.kind=='THAT'].copy()
        if f.startswith('fx_'): d['ny']=pd.to_datetime(d.tin,format='%Y.%m.%d %H:%M').dt.tz_localize('UTC').dt.tz_convert('America/New_York').dt.tz_localize(None);d['y']=d.ny.dt.year;d['day']=(d.ny+pd.Timedelta(hours=6)).dt.normalize()
        R[n]=d
    return R
per=((2005,2009),(2010,2018),(2019,2022),(2023,2026))
if __name__=='__main__':
    al=np.fromfile('/home/claude/data/ict/xau.bin',dtype=[('t','<i8'),('o','<f8'),('h','<f8'),('l','<f8'),('c','<f8'),('sid','<i4'),('mod','<i2'),('dow','<i2')]);sz=pd.Series(al['sid']).value_counts()
    days=pd.to_datetime(sz[sz>=300].index.sort_values(),unit='D');days=days[(days>='2010-12-15')&(days<='2026-10-09')&(days.dayofweek<5)];yrs=(days[-1]-days[0]).days/365.25
    SS={};P={};DR={};CO={};PRI={}
    from kelport10 import PR
    PL={'7 biểu đồ':K9[:7],'9 biểu đồ':K9[:7]+K12[10:12],'10 biểu đồ':K9[:7]+K12[9:12],'12 biểu đồ':K12}
    for k,(lab,dr,fn) in M.items():
        R=loadall(dr);allt=pd.concat(list(R.values()));allt.to_pickle(P_+fn);S={}
        for n,r in R.items():
            s=stat(r);s['p4']=[r[(r.y>=a)&(r.y<=b)].R.mean() for a,b in per];s['m2']=(r.R**2).mean();s['win2']=(r.R>0.02).mean();s['tp']=(r.how=='TP').mean();S[n]=s
        SS[k]=S
        for nm,L in PL.items():
            a=allt[allt.model.isin(L)];a=a[(a.day>='2010-12-15')&(a.day<='2026-10-09')];g=a.groupby('day').R.agg(['sum','size']);x=g['sum'].reindex(days.union(g.index)).fillna(0);n=g['size'].reindex(days).fillna(0);y=x.groupby(x.index.year).sum();mo=x.groupby(x.index.to_period('M')).sum();ao=a.sort_values('out')
            P[k,nm]=dict(n=len(a),wk=len(a)/yrs/52.18,cov=(n>0).mean(),ry=x.sum()/yrs,avg=a.R.mean(),win=(a.R>0.02).mean(),dd=dd(ao.R.values),st=streak(ao.R.values),worst=x.min(),t=x.mean()/x.std()*len(x)**.5,neg=int((y<0).sum()),ny=len(y),mneg=(mo<0).mean(),r23=x[x.index>='2023-01-01'].sum()/((days[-1]-pd.Timestamp('2023-01-01')).days/365.25),y=y.to_dict(),tp=(a.how=='TP').mean(),how=a.how.value_counts(normalize=True).to_dict());DR[k,nm]=x
            if nm=='10 biểu đồ': print(lab,{q:(round(float(v),3)) for q,v in P[k,nm].items() if q not in('y','how')},{h:round(v,3) for h,v in P[k,nm]['how'].items()},{a:round(v) for a,v in P[k,nm]['y'].items()})
    print('%-26s'%'','| '.join(M[k][0] for k in M))
    for n in SS[0]:
        o=[];b=SS[0][n]
        for k in M:
            s=SS[k][n];mu=PR[n][0]*s['avg']/b['avg'];PRI[k,n]=(round(max(mu,.01),3),float('%.2f'%s['m2']),PR[n][2]) if k else PR[n]
            o.append('%+.3f t%.1f thắng %.0f%% TP %.0f%% DD %.0f chuỗi %d m2 %.2f mu %.3f'%(s['avg'],s['t'],100*s['win2'],100*s['tp'],s['dd'],s['st'],s['m2'],PRI[k,n][0]))
        print('%-26s'%n,' | '.join(o),'gốc',PR[n])
    pickle.dump(dict(S=SS,P=P,DR=DR,PRI=PRI),open(P_+'v11.pkl','wb'))

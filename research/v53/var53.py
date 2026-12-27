import sys;sys.path.insert(0,'/home/claude/data/ea2')
from final10 import *
def port(dirn):
    L=[]
    for f,n,s in F10:
        if f in('fx_ej','fx_gj'): continue
        d=load(dirn+'/'+f,n,s);d=d[d.kind=='THAT'].copy()
        if f.startswith('fx_'): d['ny']=pd.to_datetime(d.tin,format='%Y.%m.%d %H:%M').dt.tz_localize('UTC').dt.tz_convert('America/New_York').dt.tz_localize(None);d['y']=d.ny.dt.year;d['day']=(d.ny+pd.Timedelta(hours=6)).dt.normalize()
        L.append(d)
    a=pd.concat(L);a=a[(a.day>='2010-12-15')&(a.day<='2026-10-09')];yrs=(pd.Timestamp('2026-10-09')-pd.Timestamp('2010-12-15')).days/365.25
    x=a.groupby('day').R.sum();ao=a.sort_values('out');mo=x.groupby(x.index.to_period('M')).sum();per=[a[(a.y>=u)&(a.y<=v)].R.mean() for u,v in ((2010,2018),(2019,2022),(2023,2026))]
    pm={n:(len(q),q.R.mean(),q.R.mean()/q.R.std()*len(q)**.5,(q.R>.02).mean(),(q.how=='TP').mean()) for n,q in a.groupby('model')}
    return dict(n=len(a),ry=x.sum()/yrs,avg=a.R.mean(),win=(a.R>.02).mean(),tp=(a.how=='TP').mean(),t=x.mean()/x.std()*len(x)**.5,dd=dd(ao.R.values),st=streak(ao.R.values),mneg=(mo<0).mean(),r23=x[x.index>='2023'].sum()/((pd.Timestamp('2026-10-09')-pd.Timestamp('2023-01-01')).days/365.25),per=per,pm=pm)
if __name__=='__main__':
    O={}
    for lab,d in (('Bản 5.20 (hầu hết không TP)','v52'),('TP gần','v53n'),('TP vừa','v53m'),('Bản 5.30, chỉ thêm TP, SL như cũ','v53s'),('Bản 5.30','v53')):
        O[lab]=port(d);print(lab,{k:(round(float(v),3) if not isinstance(v,(dict,list)) else '') for k,v in O[lab].items()},[round(z,3) for z in O[lab]['per']])
        for n,z in O[lab]['pm'].items(): print('    %-26s n%d %+.3f t%.2f thắng %.0f%% TP %.0f%%'%(n,z[0],z[1],z[2],100*z[3],100*z[4]))
    pickle.dump(O,open(P_+'var53.pkl','wb'))

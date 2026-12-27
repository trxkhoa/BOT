from X import *
import sys
def rd(f):
    L=[l.rstrip('\r\n').split(';') for l in open(f,encoding='utf-8-sig') if l.startswith('KETQUA')];d=pd.DataFrame([[x[1],x[2],float(x[3]),x[4],x[5],x[6],x[9],float(x[10]),float(x[11]),x[13] if len(x)>13 else '',x[14] if len(x)>14 else ''] for x in L],columns=['id','sig','R','kind','tin','tout','how','mfe','mae','why','lean'])
    p=d.id.str.extract(r'-SMC(\d)-(\d{4}\.\d\d\.\d\d)_(\d\d:\d\d)-([MB])');d['set']=p[0].astype(float);d['ny']=pd.to_datetime(p[1]+' '+p[2],format='%Y.%m.%d %H:%M');d['dir']=np.where(p[3]=='M',1,-1);d['sid']=((d.ny+pd.Timedelta(hours=6)).dt.normalize()-pd.Timestamp('1970-01-01')).dt.days;d['y']=d.ny.dt.year;return d
if __name__=='__main__':
    for f,s,sets in (('smc_nas','nas',(1,)),('smc_spx','spx',(1,)),('smc_xau','xau',(2,3)),('smc_vxau','vxau',(2,3)),('smc_eu','eu',(1,2,3))):
        e=rd(f'../ea2/v52/{f}.csv');print('##',f,'that',ln(e[e.kind=='THAT']),'| ao',e[e.kind!='THAT'].why.str[:40].value_counts().to_dict())
        for k in sets:
            q=X(s,k);r=e[e.set==k];j=q.merge(r,on='sid',how='outer',suffixes=('','_e'),indicator=True);b=j[j._merge=='both'];sm=b[b.dir==b.dir_e]
            print('  S%d'%k,'NC',ln(q)[:48],'| bot (that+ao)',ln(r)[:48],f'| trung {len(b)} cung chieu {len(sm)} lech {(sm.R-sm.R_e).abs().mean():.3f} TB lech {(sm.R_e-sm.R).mean():+.3f} | chi NC {(j._merge=="left_only").sum()} {j[j._merge=="left_only"].R.mean():+.2f} chi bot {(j._merge=="right_only").sum()} {j[j._merge=="right_only"].R_e.mean():+.2f}')
            o=sm[(sm.R-sm.R_e).abs()>.5];print('     lech >0.5R:',len(o),o[['t','mod','dir','entry','R','R_e','how','ny']].head(4).to_string().replace('\n','\n       '))

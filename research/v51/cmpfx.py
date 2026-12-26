import pandas as pd,numpy as np,pickle
O=pickle.load(open('/home/claude/data/ict/fixtr.pkl','rb'))
def rd(f):
    L=[l.rstrip('\r\n').split(';') for l in open(f,encoding='utf-8-sig') if l.startswith('KETQUA')];d=pd.DataFrame([[x[1],x[2],float(x[3]),x[4],x[5],x[6],x[9],float(x[10]),float(x[11]),x[13] if len(x)>13 else ''] for x in L],columns=['id','sig','R','kind','tin','tout','how','mfe','mae','why']);d['d']=pd.to_datetime(d.id.str.split('-').str[2].str[:10],format='%Y.%m.%d');d['dir']=np.where(d.id.str.endswith('-M'),1,-1);return d
if __name__=='__main__':
    for nm,f,lab,dr in (('USDJPY','fx_uj_nobe','mua 0:00-9:55',1),('USDJPY','fx_uj_nobe','bán 9:55-15:00',-1),('USDJPY','fx_uj','mua 0:00-9:55',1),('USDJPY','fx_uj','bán 9:55-15:00',-1),('EURJPY','fx_ej','bán 9:55-15:00',-1),('GBPJPY','fx_gj','bán 9:55-15:00',-1)):
        e=rd(f'v51/{f}.csv');r=e[(e.kind=='THAT')&(e.dir==dr)];q=O[nm,lab];j=q.merge(r,on='d',how='outer',suffixes=('','_e'),indicator=True);b=j[j._merge=='both']
        print(nm,f,lab,'nghiên cứu',len(q),'%+.3f'%q.rt.mean(),'| bot',len(r),'%+.3f'%r.R.mean(),'t%.1f'%(r.R.mean()/r.R.std()*len(r)**.5),'E[R2] %.2f'%(r.R**2).mean(),'| trùng',len(b),'lệch TB %.3f'%(b.R-b.rt).abs().mean(),'chỉ NC',[str(x)[:10] for x in j[j._merge=='left_only'].d.head(6)],(j._merge=='left_only').sum(),'chỉ bot',[str(x)[:10] for x in j[j._merge=='right_only'].d.head(6)],(j._merge=='right_only').sum(),'thoát',r.how.value_counts().to_dict(),'ảo',e[(e.kind!='THAT')&(e.dir==dr)].why.value_counts().to_dict())
    e=rd('v51/fx_uj_nobe.csv');q=O['USDJPY','bán 9:55-15:00'];r=e[(e.kind=='THAT')&(e.dir==-1)];m=q[~q.d.isin(r.d)&(q.d>'2007-06')];print(len(m),m.d.dt.strftime('%Y-%m-%d').tolist(),m.rt.mean());a=e[(e.kind!='THAT')];print(a[['id','why']].head(10).to_string())

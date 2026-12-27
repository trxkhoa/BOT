from c1 import *
from c4f import go
from d1 import R as RU
import ctx,glob
T8=pd.read_pickle('../ea2/tr8.pkl')
print(T8.groupby('model').R.agg(['size','mean','std']).round(3));print(T8.columns.tolist())
def dd(x): c=np.cumsum(x);return (np.maximum.accumulate(np.r_[0,c])[1:]-c).max()
D={}
for k,s,nm in (('S1','nas','S1 NAS'),('S1','spx','S1 SPX'),('S2','xau','S2 XAU'),('S3','xau','S3 XAU')):
    f=go(s,*RU[k]);f=f[f.radr>=.05];f['day']=pd.to_datetime(f.sid,unit='D');D[nm]=f;f.to_pickle(f'f_{nm[:2]}_{s}.pkl')
ctx._C.clear();[os.remove(x) for x in glob.glob('/tmp/s_*')]
M=T8.pivot_table(index='day',columns='model',values='R',aggfunc='sum')
for n,f in D.items(): M=M.join(f.groupby('day').b3.sum().rename(n),how='outer')
M=M[(M.index>='2010-12-15')&(M.index<='2026-10-09')]
c=M.corr(min_periods=50);print(c.loc[list(D)].round(2).T.to_string())
# cung ngay: S2 so voi pha vung A
a=T8[T8.model=='Vàng phá vùng Á'].set_index('day');b=D['S2 XAU'].set_index('day')
j=a.join(b[['dir','b3','rE','t']],how='outer',rsuffix='_s');both=j.dropna(subset=['R','b3']);print('ngay ca hai',len(both),'cung chieu',(both.dir==both.dir_s).mean(),'TB R cu',both.R.mean(),'TB S2',both.b3.mean());o=j[j.R.isna()&j.b3.notna()];print('chi S2',len(o),o.b3.mean());o=j[j.R.notna()&j.b3.isna()];print('chi cu',len(o),o.R.mean())
P=M.fillna(0)
def rep(cols,n): x=P[cols].sum(axis=1);y=(P.index[-1]-P.index[0]).days/365.25;print(f"{n:40s} R/nam {x.sum()/y:.0f} sharpe {x.mean()/x.std()*261**.5*len(x)/ (y*261)**1 if 0 else x.mean()/x.std()*(len(x)/y)**.5:.2f} DD {dd(x.values):.0f} tu 2023 {x[x.index>='2023'].sum()/3.77:.0f}")
K7=['Vàng phá vùng Á','USDJPY phá vùng Á','NAS100 vùng nhiễu','NAS100 trước giờ mở cửa','NAS100 ICT 10h','SP500 ICT 10h','USDJPY giờ chốt Tokyo']
rep(K7,'7 bieu do')
for n in D: rep(K7+[n],'+'+n)
rep(K7+['S1 NAS','S1 SPX','S3 XAU'],'+S1S1S3');rep(K7+list(D),'+tat ca');rep([k for k in K7 if k!='Vàng phá vùng Á']+list(D),'thay vang cu bang S2');rep(['Vàng phá vùng Á'],'vang cu');rep(['S2 XAU'],'S2');rep(['Vàng phá vùng Á','S2 XAU'],'ca hai');rep(['S3 XAU'],'S3');rep(['S1 NAS'],'S1 nas');rep(['S1 SPX'],'S1 spx');rep(list(D),'chi SMC')

from c8 import *
from d7 import dd,streak
T=pd.read_pickle('../ea2/tr3.pkl');T=T[T.kind=='THAT'].reset_index(drop=True)
al=np.fromfile('xau.bin',dtype=DT);h=htf(al,1440,1080);tt=((pd.to_datetime(T.tin,format='%Y.%m.%d %H:%M')-pd.Timestamp(0)).dt.total_seconds()).astype('int64').values
g=T.model.str.startswith('Vàng').values;j=np.maximum(np.searchsorted(h.t1.values,tt,side='right')-1,0);T['b']=np.where(g,h.brk.values[j]*T.dir.values,0)
print('vàng EA',T[g].groupby(np.sign(T.b[g])).R.agg(['size','mean']).round(3).to_dict())
sz=pd.Series(al['sid']).value_counts();days=pd.to_datetime(sz[sz>=300].index.sort_values(),unit='D');days=days[(days>='2010-12-15')&(days<='2026-11-13')&(days.dayofweek<5)];yrs=(days[-1]-days[0]).days/365.25
c=rule(get('nas',False));C=pd.DataFrame(dict(day=pd.to_datetime(c.sid,unit='D'),R=c.rt,out=pd.to_datetime(c.te,unit='s'),model='CRT+ABS'))
def rep(nm,a):
    a=a[a.day>='2010-12-15'];x=a.groupby('day').R.sum().reindex(days).fillna(0);n=a.groupby('day').size().reindex(days).fillna(0);ao=a.sort_values('out');y=x.groupby(x.index.year).sum();wk=n.groupby(n.index.to_period('W')).sum()
    print(f'{nm:42s} lệnh/tuần {len(a)/yrs/52.18:.1f} ngày có lệnh {(n>0).mean():.1%} TB {a.R.mean():+.3f} R/năm {x.sum()/yrs:+.1f} từ2023 {x[x.index>="2023"].sum()/3.87:+.1f} sụt {dd(ao.R.values):.1f} chuỗi {streak(ao.R.values)} t {x.mean()/x.std()*len(x)**.5:.1f} năm âm {(y<0).sum()} tháng âm {(x.groupby(x.index.to_period("M")).sum()<0).mean():.0%}')
G=T.model=='Vàng phá vùng Á';J=T.model=='USDJPY phá vùng Á';opp=G&(T.b<0);H_=T.copy();H_.loc[opp,'R']*=.5
rep('Chỉ vàng, cũ',T[G]);rep('Chỉ vàng, lọc D1',T[G&~opp])
rep('Bộ 4, cũ',T[~J]);rep('Bộ 4, lọc D1',T[~J&~opp]);rep('Bộ 4, ngược D1 nửa rủi ro',H_[~J]);rep('Bộ 5, cũ',T);rep('Bộ 5, lọc D1',T[~opp]);rep('Bộ 5, lọc D1 + CRT+ABS NAS',pd.concat([T[~opp],C]));rep('Vốn nhỏ (không vàng)',T[~G]);rep('Vốn nhỏ + CRT+ABS NAS',pd.concat([T[~G],C]))

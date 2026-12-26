import sys;sys.path.insert(0,'/home/claude/data/ea2')
from par import *
from dl import D1
from d3 import N
def cmp(f,r,nm,col='rt'):
    e=ea(f'/home/claude/data/ea2/{f}.csv');e=e[e.kind=='THAT'].copy()
    e['day']=(e.ny).dt.normalize();r=r.copy();r['day']=pd.to_datetime(r.sid,unit='D')
    x=e.merge(r,on='day',how='outer',indicator=True,suffixes=('','_r'));b=x[x._merge=='both']
    print(nm,'EA',len(e),'%+.4f'%e.R.mean(),'NC',len(r),'%+.4f'%r[col].mean(),'trùng ngày',len(b),'khác chiều',int((b.dir!=b.dir_r).sum()),'chênh TB %+.4f'%(b.R-b[col]).mean(),'|>0.3R|',int(((b.R-b[col]).abs()>.3).sum()),'tq %.4f'%b.R.corr(b[col]))
    print('  chỉ EA',x[x._merge=='left_only'].day.dt.strftime('%F').head(8).tolist(),(x._merge=='left_only').sum(),'| chỉ NC',x[x._merge=='right_only'].day.dt.strftime('%F').head(12).tolist(),(x._merge=='right_only').sum());print('  thoát',e.how.value_counts().to_dict())
    return b
if __name__=='__main__':
    b=cmp('axau',D1('xau',bp=.5,r0=1200,r1=0,mode=1,sl=0),'Vàng phá Á')
    q=b.assign(dl=(b.R-b.rt).abs()).sort_values('dl',ascending=False)[['day','dir','R','rt','how','tin','tout','mod','entry','risk','risk_r']].head(8);print(q.to_string())
    b=cmp('nnas',N('nas',bp=.5,fa=.3),'NAS nhiễu')
    q=b.assign(dl=(b.R-b.rt).abs()).sort_values('dl',ascending=False)[['day','dir','dir_r','R','rt','how','tin','tout','mod','risk','risk_r']].head(8);print(q.to_string())

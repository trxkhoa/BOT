import sys;sys.path.insert(0,'/home/claude/data/ea2')
from par import ea
import pandas as pd,numpy as np
T=pd.read_pickle('/home/claude/data/rpt/T.pkl');M=T[T.day<='2026-11-12']
for f,l in (('u2','v4.00 lịch lễ (giống lần chạy của bạn)'),('u1','v4.00 lịch thường'),('n2','v4.10 lịch lễ'),('n1','v4.10 lịch thường'),('n0','v4.10 không có lịch')):
    e=ea(f'/home/claude/data/ea2/v41/{f}.csv');q=e[(e.kind=='THAT')].copy();q['day']=q.ny.dt.normalize();q=q[q.day<='2026-11-12'];print(l,'n',len(q),'R %.2f'%q.R.sum())
    if f=='u2':
        m=M.merge(q,on='day',how='outer',indicator=True,suffixes=('','_s'));b=m[m._merge=='both'];print('  MT5 n',len(M),'R %.2f'%M.R.sum(),'| trùng ngày',len(b),'cùng chiều',int((b.d==b.dir).sum()),'cùng giờ',int((b.ny==b.ny_s).sum()),'tương quan R %.3f'%b.R.corr(b.R_s),'chỉ MT5',(m._merge=='left_only').sum(),'chỉ mô phỏng',(m._merge=='right_only').sum())
        x=b.assign(dl=(b.R-b.R_s)).sort_values('dl',key=abs,ascending=False);print(x[['ny','ny_s','R','R_s','how','how_s','nyx','tout_s']].head(12).to_string())

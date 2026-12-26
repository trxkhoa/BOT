import sys;sys.path.insert(0,'/home/claude/data/ea2')
from par import *
P='/home/claude/data/ea2/'
for s in ('xau','jpy','nas','nasict','spxict'):
    a=ea(P+f'g_{s}.csv');b=ea(P+f'v3out/r_{s}_05.csv');x=a.merge(b,on='id',how='outer',indicator=True);print('không lọc so bản 3.00',s,len(a),len(b),x._merge.value_counts().to_dict(),'lệch R',float((x.R_x-x.R_y).abs().max()))
n=ea(P+'n_xau.csv');print('vàng lọc D1: thật',(n.kind=='THAT').sum(),round(n[n.kind=='THAT'].R.mean(),3),'ảo',(n.kind!='THAT').sum(),round(n[n.kind!='THAT'].R.mean(),3))
import subprocess;print(subprocess.run("grep ';BOQUA;' n_xau.csv | cut -d';' -f7 | sort | uniq -c",shell=True,capture_output=True,text=True,cwd=P).stdout)
sys.path.insert(0,'/home/claude/data/ict');import os;os.chdir('/home/claude/data/ict')
from c8 import *
for f,s,re in (('n_crt','nas',0),('n_crtv','vnas',1)):
    e=ea(P+f+'.csv');r=rule(get(s,re));r=r[(r['mod']<945)|(r['mod']>1080)]
    e['k']=pd.to_datetime(e.tin,format='%Y.%m.%d %H:%M');r['k']=pd.to_datetime(r.t,unit='s').dt.floor('3min')
    x=e.merge(r,on='k',how='outer',indicator=True,suffixes=('','_r'));b=x[x._merge=='both'];print(f,'EA',len(e),'%+.3f'%e.R.mean(),'NC',len(r),'%+.3f'%r.rt.mean(),x._merge.value_counts().to_dict(),'ngược chiều',int((b.dir!=b.dir_r).sum()),'chênh TB %+.4f'%(b.R-b.rt).mean(),'tq %.3f'%b.R.corr(b.rt),e.kind.value_counts().to_dict())
    print('  chỉ EA',x[x._merge=='left_only'].k.head(6).tolist(),'chỉ NC',x[x._merge=='right_only'].k.head(8).tolist())

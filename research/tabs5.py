from c8 import *
from c4 import D
from c2 import pool,P1
import pickle
def per(d,c='rt'): 
    d=d[d[c].notna()];return [float(d[(d.y>=a)&(d.y<=b)][c].mean()) if ((d.y>=a)&(d.y<=b)).sum()>=25 else None for a,b in ((2005,2009),(2010,2018),(2019,2022),(2023,2026))]+[float(d[c].mean()),float(st(d,c)[2]),len(d)]
X={}
# loc D1
F_=[]
for n,(s,re,d) in D.items():
    a,v=bars(s);d=d.sort_values('t').reset_index(drop=True);h=htf(a,1440,1080);j=np.maximum(np.searchsorted(h.t1.values,d.t.values,side='right')-1,0);b=h.brk.values[j]*d.dir.values
    F_.append((n,'Ngược nến D1 đã đóng phá vùng',per(d[b<0])));F_.append((n,'Còn lại',per(d[b>=0])))
X['d1']=F_
# CRT tho
Z=[]
for lab,H,mode,tf,col in (('CRT H4, chờ nến 2 đóng, TP 2R',240,0,15,'r2'),('CRT H4 + TBS M15, TP phía đối diện',240,1,15,'ropp'),('CRT H1, chờ nến 2 đóng, TP 2R',60,0,15,'r2'),('CRT H1 + TBS M5, TP phía đối diện',60,1,5,'ropp'),('CRT D1 + TBS M15, giữ tới 15:55',1440,1,15,'rt')):
    for m,s in (('Vàng','xau'),('NAS100','nas'),('SP500','spx'),('USDJPY','jpy')): Z.append((lab,m,per(CR(s,H=H,mode=mode,tf=tf,bp=BP[s]),col)))
X['raw']=Z
B=[]
for lab,H,mode,tf in (('CRT H4, chờ nến 2 đóng',240,0,15),('CRT H4 + TBS M15',240,1,15),('CRT D1 + TBS M15',1440,1,15)):
    d=pool(H=H,mode=mode,tf=tf)
    for nm,m in (('Không lọc',d.vr>-1),('Khối lượng từ 1,5 lần trung bình',d.vr>=1.5),('Hấp thụ: khối lượng từ 1,5 lần, delta ngược, đóng nửa ngược cú quét',(d.vr>=1.5)&(d.dl<0)&(d.cp>=.5))):
        q=d[m];B.append((lab,nm,[float(q[(q.y>=a)&(q.y<=b)].r2.mean()) for a,b in P1]+[float(q.r2.mean()),float(st(q,'r2')[2]),len(q)]))
X['abs']=B
K=[]
for n,ss,re in (('NAS100, nguồn chính 2010-2026',('nas',),0),('NAS100, Oanda 2005-2020, khối lượng thật',('vnas',),1),('Hợp đồng NQ 8/2024-10/2026, khối lượng thật',('vfnq',),1),('SP500, nguồn chính 2010-2026',('spx',),0),('SP500, Oanda 2005-2020, khối lượng thật',('vspx',),1),('Russell 2000, Oanda, khối lượng thật',('vrut',),1),('Vàng, nguồn chính',('xau',),0),('Vàng, Oanda, khối lượng thật',('vxau',),1),('USDJPY',('jpy',),0),('DAX, CAC, FTSE, Nikkei',('dax','cac','fts','nik'),0)): K.append((n,per(pd.concat([rule(get(s,re)) for s in ss]))))
d=pd.concat([rule(get(s,False,bp=0,slip=0)) for s in ('rnas','rn11','rn12','rn13','rn14')]);K.append(('Giá ngẫu nhiên tự tạo, không phí (phải gần 0)',per(d)));X['lock']=K
W=[]
for n,f in (('Đủ điều kiện',lambda d:rule(d)),('Bỏ điều kiện hấp thụ',lambda d:d[(d.pdx==1)&(d.b>=0)]),('Bỏ điều kiện nến D1',lambda d:d[(d.V>=1.5)&(d.cp>=.5)&(d.pdx==1)]),('Bỏ điều kiện quét đỉnh/đáy phiên trước',lambda d:d[(d.V>=1.5)&(d.cp>=.5)&(d.b>=0)])): W.append((n,per(f(get('nas',False))),per(f(get('vnas',True)))))
X['drop']=W
g=pd.read_pickle('crtgrid.pkl');X['grid']=dict(n=len(g),pos=float((g.rI>0).mean()),t2=int((g.tI>=2).sum()),iO=float(g[g.tI>=2].rO.mean()),iI=float(g[g.tI>=2].rI.mean()),oos2=int((g[g.tI>=2].tO>=2).sum()))
C=pd.read_pickle('ctx.pkl');Y=[]
for n in ('Vàng phá Á','JPY phá Á','NAS nhiễu'):
    d=C[n]
    for l,m in (('Tất cả',d.rt>-99),('ABS M5 ủng hộ lệnh',d.absF5),('ABS M5 chống lệnh',d.absA5),('ABS M15 ủng hộ lệnh',d.absF15),('ABS M15 chống lệnh',d.absA15),('CRT H4 thuận',d.h4_crt>0),('CRT H4 ngược',d.h4_crt<0)): Y.append((n,l,per(d[m])))
X['ctx']=Y
a,v=bars('v1xau',True);d=D1('v1xau',bp=.5,slip=.5,**A_).sort_values('t').reset_index(drop=True);h=htf(a,1440,1080);j=np.maximum(np.searchsorted(h.t1.values,d.t.values,side='right')-1,0);d['b']=h.brk.values[j]*d.dir;x=d[d.t>=pd.Timestamp('2026-11-14').timestamp()];X['fresh']=[(len(q),float(q.rt.mean()),float(q.rt.sum())) for q in (x,x[x.b>=0],x[x.b<0])]
pickle.dump(X,open('/home/claude/data/ea2/crt.pkl','wb'));print(X['grid'],X['fresh']);[print(z) for z in X['drop']]

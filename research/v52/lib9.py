from b1 import *
import pickle,glob
import X as Xm
from X import X,ln
from lean import rd2
O={}
P=((2005,2009),(2010,2018),(2019,2022),(2023,2026))
def q(d,c='R'):
    n,m,t=st(d[c].values,d.sid.values);return [int(n),float(m),float(t)]+[float(d[(d.y>=a)&(d.y<=b)][c].mean()) if ((d.y>=a)&(d.y<=b)).sum()>=15 else None for a,b in P]
# 1. cach vao lenh SMC nguyen ban, M15 va H1, TP 2R
MN={0:'Vào ngay khi nến đóng phá cấu trúc (BOS/CHoCH)',1:'Chờ giá hồi về mép order block',2:'Chờ giá hồi về giữa order block',3:'Chờ giá hồi về FVG trong nhịp phá',4:'Chờ giá hồi 70,5% nhịp phá (OTE)',5:'Chạm order block rồi đợi CHoCH khung M1',6:'Quét swing rồi đóng lại (liquidity grab)',7:'Breaker block'}
raw=[]
for tf in (15,60):
    D={s:base(s,tf,3) for s in ('xau','nas','spx','eu')}
    for m,nm in MN.items(): raw.append([('M15' if tf==15 else 'H1'),nm]+[(int((D[s]['mode']==m).sum()),float(D[s][D[s]['mode']==m].r2.mean())) for s in D])
for f in glob.glob('/tmp/s_*'): os.remove(f)
O['raw']=raw
# 2. quet
sc=[]
G=pd.read_pickle('s2b.pkl')
for s,nm in (('xau','Vàng'),('nas','NAS100'),('spx','US500'),('eu','EURUSD'),('rxau','Giá ngẫu nhiên theo nhịp của vàng'),('rnas','Giá ngẫu nhiên theo nhịp của NAS100'),('neu1','Giá ngẫu nhiên theo nhịp của EURUSD')):
    g=G[(G.s==s)&(G.n1>=150)];a=g[g.t1>2];sc.append([nm,len(g),float((g.M>0).mean()),float(g['T'].max()),len(a),float(a.mo.mean()),float((a.mo>0).mean())])
O['scan']=sc
# 3. ba thiet lap
rb=[]
us=lambda d:d[d.dir>0]
def add(k,lab,d): rb.append([k,lab]+q(d))
for k,main,alt in ((2,('xau','Vàng'),('vxau','Vàng, nguồn giá Oanda')),(3,('xau','Vàng'),('vxau','Vàng, nguồn giá Oanda'))):
    add(k,'Đúng luật của bot',X(main[0],k));add(k,alt[1],X(alt[0],k))
    for tf in (10,12,20,30): add(k,f'Khung M{tf} thay vì M15',X('xau',k,tf))
    for sw in (2,4,5): add(k,f'Swing {sw} nến thay vì 3',X('xau',k,None,sw))
    add(k,'Phí và trượt giá gấp đôi',X('xau',k,bp=1.,slip=1.));add(k,'Không dời SL về entry',X('xau',k,be=0));add(k,'Dời SL về entry khi lãi 1,5R',X('xau',k,be=1.5))
    for s,nm in (('xag','Bạc'),('nas','NAS100'),('spx','US500'),('eu','EURUSD'),('uj','USDJPY'),('rxau','Giá ngẫu nhiên')): add(k,nm,X(s,k))
for nm,s,alt,f in (('NAS100','nas','vnas',lambda d:d),('US500, chỉ mua','spx','vspx',us)):
    add(1,f'{nm}: đúng luật của bot',f(X(s,1)));add(1,f'{nm}: nguồn giá Oanda',f(X(alt,1)))
    for tf in (3,4,6,7,10): add(1,f'{nm}: khung M{tf} thay vì M5',f(X(s,1,tf)))
    for sw in (2,5): add(1,f'{nm}: swing {sw} nến thay vì 3',f(X(s,1,None,sw)))
    add(1,f'{nm}: phí và trượt giá gấp đôi',f(X(s,1,bp=2*Xm.BP[s],slip=1.)));add(1,f'{nm}: không dời SL về entry',f(X(s,1,be=0)));add(1,f'{nm}: vào sau 9:30',f(X(s,1,t0=570,t1=900)))
d=X('spx',1);add(1,'US500: lệnh bán (bot chỉ chạy ảo)',d[d.dir<0]);d=X('vspx',1);add(1,'US500: lệnh bán, nguồn giá Oanda',d[d.dir<0])
for s,nm in (('vrut','Russell 2000'),('dax','DAX'),('fts','FTSE'),('nik','Nikkei'),('xau','Vàng'),('eu','EURUSD')): add(1,nm,X(s,1))
R_=[X(s,1) for s in ('rnas','rn11','rn12','rn13','rn14')];z=pd.concat([r.assign(sid=r.sid+i*100000) for i,r in enumerate(R_)]);add(1,'Giá ngẫu nhiên, 5 chuỗi',z)
O['rb']=rb
# 4. nhan
A=pd.read_pickle('lean.pkl');NM={'xau':'Vàng phá vùng Á','jpy':'USDJPY phá vùng Á','nas':'NAS100 vùng nhiễu','pre':'NAS100 trước giờ mở cửa','fx_uj':'USDJPY giờ chốt Tokyo'}
o=[]
for f,nm in NM.items():
    d=A[A.f==f];sid=pd.factorize(d.sid)[0];d=d.assign(sid=sid);a=d[d.lean=='SMC'];b=d[d.lean=='ICT'];o.append([nm,len(a),float(a.R.mean()),len(b),float(b.R.mean())]+[float(d[(d.S>=x)&(d.S<=y)].R.mean()) for x,y in ((0,1),(2,2),(3,5))]+[float(d[(d.I>=x)&(d.I<=y)].R.mean()) for x,y in ((0,1),(2,2),(3,5))])
O['lean']=o
o=[]
B=A[A.f.isin(NM)]
for i,nm in enumerate(('Cấu trúc M15 cùng chiều','Cấu trúc H1 cùng chiều','Có BOS/CHoCH M15 cùng chiều trong 2 giờ qua','Có quét swing M15 trong 2 giờ qua','Giá ở nửa có lợi của nhịp swing M15')): m=((B.smc.values>>i)&1)==1;o.append(['SMC',nm,int(m.sum()),float(B.R[m].mean()),float(B.R[~m].mean())])
for i,nm in enumerate(('Trong killzone','Đúng phía giá mở cửa nửa đêm','Phiên đã quét thanh khoản phía ngược','Bias D1 cùng chiều','Có FVG M15 cùng chiều trong 1 giờ qua')): m=((B.ict.values>>i)&1)==1;o.append(['ICT',nm,int(m.sum()),float(B.R[m].mean()),float(B.R[~m].mean())])
O['item']=o
# 5. EURUSD chay that trong gia lap
from cmpx import rd
e=rd('../ea2/v52/smc_eu.csv');e=e[e.kind=='THAT'];O['eu']=[[f'Thiết lập {k}']+q(e[e.set==k]) for k in (1,2,3)]+[['Cả ba']+q(e)]
pickle.dump(O,open('../ea2/lib9.pkl','wb'))
for k,v in O.items(): print(k);[print('  ',[round(x,3) if isinstance(x,float) else x for x in z]) for z in v]

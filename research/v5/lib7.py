from n7 import *
import pickle
def q(d,c='rt'):
    x=d[c];p=lambda a,b:(float(x[(d.y>=a)&(d.y<=b)].mean()) if ((d.y>=a)&(d.y<=b)).sum()>=25 else None);return [int(len(d)),float(x.mean()),float(x.mean()/x.std()*len(x)**.5),p(2005,2009),p(2010,2018),p(2019,2022),p(2023,2026)]
O={}
G=pd.read_pickle('n2.pkl');G=G[G['loc']=='lọc + T2-T4'];W=['macro 9:50-10:10','10-11 (đang dùng)','macro 10:50-11:10','PM 13:30-14','macro 13:50-14:10','macro 14:50-15:10','MOC 15:15-15:45'];o=[]
for w in W:
    for tf in (1,2,3,5):
        z=G[(G.w==w)&(G.tf==tf)&G.s.isin(['nas','spx'])]
        if len(z)<2: continue
        n=z.n.sum();o.append([w,tf,int(n)]+[float((z[c]*z.n).sum()/n) for c in ('avg','a','b','c')])
O['win']=o;A=pd.read_pickle('n2.pkl');s=A[(A.a>.05)];s=s[s.a*np.sqrt(s.n*.53)/1.35>=1.5];O['sel']=(len(A),len(s),float(s.a.mean()),float(s.b.mean()),float(s.c.mean()))
O['step']=[[lab,st]+q(N(s_,bp=bp,slip=.5,fa=.3,step=st)) for lab,s_,bp in (('NAS100','nas',.5),('NAS100, nguồn Oanda','vnas',.5),('SP500','spx',.7)) for st in (30,15,10,5)]
r=[]
for lab,s_,bp in (('Vàng phá vùng Á','xau',.5),('USDJPY phá vùng Á','jpy',.7)):
    d=D1(s_,bp=bp,slip=.5,**A_,max=2);r.append([lab+', lần 2']+q(d[d.nth==2]))
d=N('nas',bp=.5,slip=.5,fa=.3,max=2);r.append(['NAS100 vùng nhiễu, lần 2']+q(d[d.nth==2]))
for s_,bp,lab in (('nas',.5,'NAS100'),('spx',.7,'SP500')):
    a=flt(cand(s_,2,bp));b=flt(cand(s_,3,bp));u=a[~a.sid.isin(b.sid)];r.append([f'ICT 10h {lab}: khung M2 thấy, M3 không thấy']+q(u,'r2'))
O['re']=r
flt3=lambda d:d[d.rng<=.3]
o=[]
for a in (420,450,480,495,510,525,540): o.append([f'Vùng {a//60}:{a%60:02d}-9:30, nến M1 đóng']+q(flt3(PM('nas',a=a))))
for k in (2,3,5): o.append([f'Vùng 8:30-9:30, nến M{k} đóng']+q(flt3(PM('nas',k=k))))
o.append(['Vùng 8:30-9:30, vào ngay khi chạm (không đợi nến)']+q(flt3(PM('nas',mode=1))));o.append(['Vùng 8:30-9:30, không lọc độ rộng']+q(PM('nas')));d=PM('nas');o.append(['Chỉ các ngày vùng rộng trên 30% biên độ ngày']+q(d[d.rng>.3]))
for c in (1.5,2.,3.): o.append([f'Vùng 8:30-9:30, phí {c:.1f} phần vạn (mặc định 1,0)'.replace('.',',')]+q(flt3(PM('nas',bp=c/2,slip=c/2))))
O['nb']=o;o=[]
for lab,s_,bp in (('NAS100, nguồn chính','nas',.5),('NAS100, nguồn Oanda','vnas',.5),('Hợp đồng NQ','vfnq',.5),('SP500','spx',.7),('SP500, nguồn Oanda','vspx',.7),('Russell 2000','vrut',1.5),('DAX','dax',.7),('Vàng','xau',.5),('USDJPY','jpy',.7),('EURUSD','eur',.7)): o.append([lab]+q(flt3(PM(s_,bp=bp))))
R=pd.concat([flt3(PM(x,bp=0,slip=0)) for x in ('rnas','rn11','rn12','rn13','rn14')]);o.append(['Giá ngẫu nhiên (5 chuỗi, không phí)']+q(R));O['src']=o
o=[]
for T,nm in ((1200,'20:00 (Tokyo)'),(120,'2:00'),(180,'3:00 (London)'),(500,'8:20 (COMEX)'),(510,'8:30 (giờ ra tin)'),(570,'9:30 (chứng khoán Mỹ)'),(600,'10:00'),(810,'13:30 (đầu phiên chiều)')):
    rr=[nm]
    for s_,bp in (('xau',.5),('jpy',.7),('nas',.5),('spx',.7),('eur',.7),('gbp',.8)):
        d=D1(s_,bp=bp,slip=.5,r0=(T-60)%1440,r1=T,mode=0,k=1,sl=0,last=(T+90)%1440,flat=955);rr.append(float(d[d.rng<=.3].rt.mean()))
    o.append(rr)
O['hr']=o
# khoảng trống mở cửa
def org(s,bp):
    a,v=bars(s);A=pd.DataFrame({k:np.asarray(a[k]) for k in ('t','o','h','l','c','sid','mod')});r=A[(A['mod']>=570)&(A['mod']<975)];g=r.groupby('sid');D_=pd.DataFrame(dict(o=g.o.first()));D_['pc']=g.c.last().shift(1);S=A.groupby('sid');D_['atr']=(S.h.max()-S.l.min()).shift(1).rolling(14).mean();D_=D_.dropna();D_['g']=(D_.o-D_.pc)/D_.atr;f=r[r['mod']<600].groupby('sid');m=(D_.o+D_.pc)/2;D_['lo']=f.l.min();D_['hi']=f.h.max();D_['hit']=np.where(D_.g>0,D_.lo<=m,D_.hi>=m);y=pd.to_datetime(D_.index,unit='D').year
    b=pd.cut(D_.g.abs(),[0,.05,.1,.2,.4,9]);return [int(len(D_)),float(D_.hit.mean())]+[float(D_.hit[(y>=p)&(y<=q_)].mean()) for p,q_ in ((2010,2018),(2019,2022),(2023,2026))]+D_.groupby(b,observed=True).hit.mean().astype(float).tolist()
O['org']={'NAS100':org('nas',.5),'SP500':org('spx',.7)}
pickle.dump(O,open('../ea2/lib7.pkl','wb'));
for k,v in O.items(): print(k);[print('  ',x) for x in (v if isinstance(v,list) else [v])]

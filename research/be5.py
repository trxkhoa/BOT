from m3 import *
B=book();X=[]
for n,s,bp in (('NAS nhiễu','nas',.5),('NAS nhiễu Oanda','vnas',.5)):
    d,_=feat(s,bp=bp);d=d[(d.o-d.pc)*d.dir>0].reset_index(drop=True);B[n]=(s,d,bp)
PO=(('Giữ SL gốc',{}),('Về entry khi lãi 0,5R',dict(be=.5)),('Về entry khi lãi 0,75R',dict(be=.75)),('Về entry khi lãi 1R',dict(be=1.)),('Về entry khi lãi 1,5R',dict(be=1.5,off=.05)),('Về entry khi lãi 2R',dict(be=2.,off=.05)),('SL chạy theo cách 1R, từ khi lãi 1R',dict(trail_b=1.,trail_k=1.)),('Chốt nửa ở 1R, phần còn lại về entry',dict(part_b=1.,part_q=.5,part_be=True)),('Đặt TP 2R',dict(tp=2.)))
NMx={'Vàng':'Vàng phá vùng Á (đã lọc D1)','Vàng Oanda':'Vàng, nguồn Oanda 2006-2020','USDJPY':'USDJPY phá vùng Á','NAS nhiễu':'NAS100 vùng nhiễu (đã lọc khoảng trống)','NAS nhiễu Oanda':'NAS100 vùng nhiễu, nguồn Oanda 2005-2020','NAS ICT':'NAS100 ICT 10h','SPX ICT':'SP500 ICT 10h'}
for n in NMx:
    s,d,bp=B[n];d=d.copy();ict='ICT' in n
    if ict: d['x']=d.rt
    y=d.y.values
    for lab,p in PO:
        if ict and lab=='Đặt TP 2R': continue
        q=dict(p)
        if ict: q['tp']=2.
        r,w=ap(s,d,bp,**q);g=lambda a,b:float(r[(y>=a)&(y<=b)].mean()) if ((y>=a)&(y<=b)).sum()>=20 else None
        X.append((NMx[n],lab,len(r),float(r.mean()),g(2005,2009),g(2010,2018),g(2019,2022),g(2023,2026),float((r>.02).mean()),dd(r),streak(np.where(abs(r)<.06,0,r))))
G=[]
for s,l,bp in (('nas','NAS100, nguồn chính',.5),('vnas','NAS100, Oanda',.5),('vfnq','Hợp đồng NQ 2024-2026',.5),('spx','SP500, nguồn chính',.7),('vspx','SP500, Oanda',.7),('vrut','Russell 2000, Oanda',1),('rnas','Giá ngẫu nhiên, không phí (phải gần nhau)',0)):
    d,_=feat(s,bp=bp);m=(d.o-d.pc)*d.dir>0
    for k,q in (('Cùng chiều khoảng trống',d[m]),('Ngược chiều',d[~m])): G.append((l,k,len(q),float(q.rt.mean()))+tuple(float(q[(q.y>=a)&(q.y<=b)].rt.mean()) if ((q.y>=a)&(q.y<=b)).sum()>=25 else None for a,b in ((2005,2009),(2010,2018),(2019,2022),(2023,2026))))
pickle.dump(dict(be=X,gap=G),open('/home/claude/data/ea2/be.pkl','wb'))
for x in X: print(x)
for x in G: print(x)

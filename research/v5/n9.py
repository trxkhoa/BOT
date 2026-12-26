from n7 import *
print('== Phá vùng 60 phút trước mốc T, M1 đóng ngoài, vùng<=0,3 ADR, SL đối diện, đóng 15:55 (hoặc +6h)')
C={'xau':.5,'jpy':.7,'nas':.5,'spx':.7,'eur':.7,'gbp':.8}
for T,nm in ((1200,'20:00 Tokyo'),(120,'2:00'),(180,'3:00 London'),(500,'8:20 COMEX'),(510,'8:30 tin'),(570,'9:30'),(600,'10:00'),(810,'13:30 chiều')):
    for s,bp in C.items():
        try: d=D1(s,bp=bp,slip=.5,r0=(T-60)%1440,r1=T,mode=0,k=1,sl=0,last=(T+90)%1440,flat=955)
        except Exception as e: continue
        if len(d)<300: continue
        d=d[d.rng<=.3];x=d.rt;t=x.mean()/x.std()*len(x)**.5
        print(f'{nm:12s} {s}',L(d),'<<<' if t>2 else '')
print('== NAS 8:30-9:30 lọc vùng, phí');
for bp,sl_ in ((.5,.5),(1,.5),(1,1),(1.5,1.5)):
    d=PM('nas',bp=bp,slip=sl_);d=d[d.rng<=.3].reset_index(drop=True);r,_=ap('nas',d,bp,slip=sl_,be=1.5,off=.05);print(bp+sl_,line(r,d.y.values))
for q in (.15,.2,.25,.3,.35,.4,.5): d=PM('nas');d=d[d.rng<=q];print('ngưỡng',q,L(d))
d=PM('nas');d=d[d.rng<=.3].reset_index(drop=True);r,_=ap('nas',d,.5,be=1.5,off=.05);d['r']=r
B=book();s,nz,_=B['NAS nhiễu'];nz=nz.copy();nz['r'],_=ap('nas',nz,.5,be=1.5,off=.05);ic=B['NAS ICT'][1].copy();ic['r'],_=ap('nas',ic,.5,be=1.5,off=.05,tp=2.);sx=B['SPX ICT'][1].copy();sx['r'],_=ap('spx',sx,.7,be=1.5,off=.05,tp=2.);g=B['Vàng'][1].copy();g['r'],_=ap('xau',g,.5);u=B['USDJPY'][1].copy();u['r'],_=ap('jpy',u,.7,be=1.5,off=.05)
S=pd.DataFrame({k:z.groupby('sid').r.sum() for k,z in (('PM',d),('Nhiễu',nz),('NAS10h',ic),('SPX10h',sx),('Vàng',g),('JPY',u))});print(S.corr().round(2).to_string())
m=d.merge(nz[['sid','dir','r','t']],on='sid',suffixes=('','_n'));print('ngày có cả hai',len(m),'cùng chiều %.0f%%'%(100*(m.dir==m.dir_n).mean()),'| cùng: PM %+.2f nhiễu %+.2f | ngược: PM %+.2f nhiễu %+.2f'%(m[m.dir==m.dir_n].r.mean(),m[m.dir==m.dir_n].r_n.mean(),m[m.dir!=m.dir_n].r.mean(),m[m.dir!=m.dir_n].r_n.mean()))
S.fillna(0).to_pickle('n9_S.pkl')

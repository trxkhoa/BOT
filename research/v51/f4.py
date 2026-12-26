# mô hình ICT 10h đang dùng cho NAS/SPX, đặt nguyên lên các cặp tiền; 2005-2009 chưa ai nhìn thấy
import s3;from s3 import *
from f1 import C_,NMF,PER
def g(d,c='r2'):
    x=d[c];o=' '.join('%+.3f(%d)'%(d[(d.y>=a)&(d.y<=b)][c].mean(),((d.y>=a)&(d.y<=b)).sum()) if ((d.y>=a)&(d.y<=b)).sum()>=40 else '   -  ' for a,b in PER);return f'n{len(d):5d} {x.mean():+.3f} t{x.mean()/x.std()*len(x)**.5:+.1f} | {o}'
def flt(d): return d[(d.mido>0)&d.prem.astype(bool)&(d.dow<=2)]
FS=[s for s in C_ if s!='xau']
for s in FS: s3.DD[s]=daily(s)
if __name__=='__main__':
    for lab,(ws,we) in {'10-11h':(600,660),'8:30-10h':(510,600),'3-5h':(180,300),'2-3h':(120,180),'13:30-14:30':(810,870)}.items():
        print('=====',lab);A=[]
        for s in FS:
            d=add(one(s,dict(ws=ws,we=we,cancel=we+30,tf=3,ent=2,sl=2,bp=C_[s]+.5,mask=3)));f=flt(d);A.append(f);print(f'{NMF[s]:7s} lọc',g(f),'| T5-6',g(d[(d.mido>0)&d.prem.astype(bool)&(d.dow>2)])[:24],'| không lọc',g(d)[:24])
        a=pd.concat(A);print('GỘP lọc',g(a))

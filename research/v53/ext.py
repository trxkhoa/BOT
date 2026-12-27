from cmp53 import *
import numpy as np
def q(f,k=('THAT',)):
    try: return load(f,k)
    except FileNotFoundError: return None
print('== nguồn Oanda: v5.20 so v5.30')
OA={'xau':'v53/vxau','nas':'v53/vnas','pre':'v53/vpre','nasict':'v53/vnasict','spxict':'v53/vspxict','smc_xau':'v52/smc_vxau','smc_nas':'v52/smc_vnas','smc_spx':'v52/smc_vspx'}
o={}
for f,a in OA.items():
    A,B=q(a),q('v53o/'+f)
    if f=='smc_spx': A=A[A.dir>0]
    o[f]=(len(A),A.R.mean(),tst(A.R.values),len(B),B.R.mean(),tst(B.R.values),(B.how=='TP').mean());print(f,'v5.20 %d %+.3f t%.2f | v5.30 %d %+.3f t%.2f TP %.1f%%'%(o[f][:6]+(100*o[f][6],)))
print('== phí gấp đôi');c={}
for n,f in FN.items(): B=q('v53c/'+f);c[f]=(len(B),B.R.mean(),tst(B.R.values));print(f,'%d %+.3f t%.2f'%c[f])
print('== giá ngẫu nhiên');rr=[]
for s in ('rnas','rn11'):
    for k in ('nas','pre','smcx','smcn','xau','ict','fx'):
        B=q(f'v53r/{s}_{k}')
        if B is None: continue
        rr.append((s,k,len(B),B.R.mean(),tst(B.R.values),(B.how=='TP').mean()));print('%s %s %d %+.3f t%.2f TP %.1f%%'%(rr[-1][:5]+(100*rr[-1][5],)))
print('== chốt Tokyo EURJPY, GBPJPY');e={}
for f in ('fx_ej','fx_gj'):
    A,B=q('v51/'+f),q('v53/'+f);print(f,'v5.10',st(A));print(f,'v5.30',st(B));e[f]=(len(B),B.R.mean(),(B.R**2).mean())
A,B=q('v52/smc_eu'),q('v53/smc_eu');print('EURUSD',st(A));print('EURUSD',st(B))
for k in (16,17,18): x=B[B.type==k];print('  thiết lập',k-15,st(x))
print('== khởi động lại')
import glob
for f in sorted(glob.glob(E2+'v53/rs_*_r.csv')):
    k=f[len(E2):-4];A,B=q(k[:-2],('THAT','AO')),q(k,('THAT','AO'));m=A.merge(B,on='id',how='outer',indicator=True);b=m[m._merge=='both'];print(k,len(A),len(B),m._merge.value_counts().to_dict(),'lệch R lớn nhất %.4f'%(b.R_x-b.R_y).abs().max() if len(b) else '')
import pickle;pickle.dump(dict(oanda=o,cost=c,rnd=rr),open("/home/claude/data/tp/ext.pkl","wb"));print("== bot so bản nghiên cứu")


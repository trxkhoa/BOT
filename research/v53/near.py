# Bảng cho Excel: TP gần, vừa, tối ưu, không TP; với SL và cách dời của bản 5.30
from C import *
NOW={'Vàng phá vùng Á':('1 vùng','Về entry 1,5R','Vùng 6×'),'USDJPY phá vùng Á':('1 vùng','Về entry 1,5R','Vùng 6×'),'NAS100 vùng nhiễu':('0.3 ADR','Chạy theo 1R','2R'),'NAS100 trước giờ mở cửa':('0.3 ADR','Về entry 1R','Vùng 7×'),'NAS100 ICT 10h':('1 gốc','Về entry 1,5R','Ngày trước 0.5'),'SP500 ICT 10h':('1 gốc','Về entry 1,5R','Ngày trước 0.5'),'USDJPY giờ chốt: mua':('0.5 ADR','Về entry 1,5R','ADR phiên 1.5×'),'USDJPY giờ chốt: bán':('0.2 ADR','Về entry 1,5R','ADR phiên 1×'),'Vàng SMC2':('1 gốc','Về entry 3R','Vùng 6×'),'Vàng SMC3':('1 gốc','Về entry 3R','ADR phiên 2×'),'NAS100 SMC1':('1 gốc','Về entry 3R','Ngày trước 1'),'SP500 SMC1 mua':('1 gốc','Về entry 3R','Ngày trước 1')}
LAD={'Vùng':['Vùng 1×','Vùng 2×','Vùng 3×','Vùng 4×','Vùng 5×','Vùng 6×','Vùng 7×','Vùng 8×'],'ADR phiên':['ADR phiên 0.75×','ADR phiên 1×','ADR phiên 1.25×','ADR phiên 1.5×','ADR phiên 2×','ADR phiên 2.5×'],'Ngày trước':['Ngày trước 0.25','Ngày trước 0.5','Ngày trước 0.75','Ngày trước 1','Ngày trước 1.5'],'2R':['1R','1.5R','2R','2.5R','3R','4R']}
LAD['Vùng 7×']=['Vùng 1×','Vùng 2×','Vùng 3×','Vùng 5×','Vùng 6×','Vùng 7×','Vùng 8×','Vùng 10×']
def cell(nm,s,e,t):
    g=G(nm);x=g['r'][:,g['S'].index(s),g['B'].index(e),g['T'].index(t)];h=(g['h'][:,g['S'].index(s),g['B'].index(e),g['T'].index(t)]==3).mean();y=g['d'].y.values;f=lambda a,b:float(x[(y>=a)&(y<=b)].mean());yr=(g['d'].t.max()-g['d'].t.min())/86400/365.25
    return dict(n=len(x),avg=float(x.mean()),t=float(tst(x)),win=float((x>.02).mean()),hit=float(h),a10=f(2010,2018),a19=f(2019,2022),a23=f(2023,2026),t19=float(tst(x[y>=2019])),ry=float(x.sum()/yr),m2=float((x**2).mean()))
O={'lad':{},'sl':{},'now':NOW,'base':BASE,'be':{}}
for nm,(s,e,t) in NOW.items():
    fam=next(k for k in (['Vùng 7×'] if t=='Vùng 7×' else [])+['Vùng','ADR phiên','Ngày trước','2R'] if t.startswith(k));O['lad'][nm]=[(q,cell(nm,s,e,q)) for q in ['Không TP']+LAD[fam]]
    g=G(nm);b=BASE[nm];O['sl'][nm]=[(q,cell(nm,q,e,t)) for q in g['S']];O['be'][nm]=[(q,cell(nm,s,q,t)) for q in g['B']]
    print('\n',nm,s,e,t)
    for k in ('lad','sl','be'): print(k,' | '.join('%s %+.3f t%.2f w%.0f h%.0f'%(q,c['avg'],c['t'],100*c['win'],100*c['hit']) for q,c in O[k][nm]))
# tổng số cách đã thử, và mức tương quan giữa 2010-18 với 2019-26
n=0;W=[]
for nm in BASE:
    g=G(nm);r=g['r'];n+=r.shape[1]*r.shape[2]*(r.shape[3]);y=g['d'].y.values;tr=(y>=2010)&(y<=2018);oo=y>=2019;S,B,T=g['S'],g['B'],g['T']
    X=np.array([[[tst(r[tr,a,c,k]) for k in range(1,len(T))] for c in range(len(B))] for a in range(len(S))]);Y=np.array([[[tst(r[oo,a,c,k]) for k in range(1,len(T))] for c in range(len(B))] for a in range(len(S))]);b=BASE[nm];i=(S.index(b[0]),B.index(b[1]),T.index(b[2]));c_=NOW[nm];z=(S.index(c_[0]),B.index(c_[1]),T.index(c_[2]));m=X>=np.sort(X.ravel())[-40]
    j=np.unravel_index(X.argmax(),X.shape);W.append((nm,S[j[0]]+', '+B[j[1]]+', '+T[j[2]+1],float(X.max()),float(Y[j]),float(Y[m].mean()),float(tst(r[tr][:,i[0],i[1],i[2]])),float(tst(r[oo][:,i[0],i[1],i[2]])),float(tst(r[tr][:,z[0],z[1],z[2]])),float(tst(r[oo][:,z[0],z[1],z[2]])),float(np.corrcoef(X.ravel(),Y.ravel())[0,1])))
O['wf']=W;O['ncomb']=n;print('tổng số cách',n)
for w in W: print(w)
pickle.dump(O,open('near.pkl','wb'))

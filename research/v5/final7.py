from final6 import *
from mc3 import sim
from tabs3x import one
V=pickle.load(open(P_+'v6.pkl','rb'));MC={};BC={}
NW='Bản 5.00: bộ 6 biểu đồ (đề xuất)';SW='Bản 5.00: 5 biểu đồ, không vàng (vốn nhỏ)'
for nm in (NW,SW):
    for shr in (1,.5,0):
        for rk in (.1,.15,.25,.35): MC[nm,shr,rk]=sim(V['DR6'][nm],shr,rk)
        for rk in (.1,.15,.25): BC[nm,shr,rk]=one(V['DR6'][nm],shr,rk,6,5)
        print(nm[:40],shr,{rk:(round(MC[nm,shr,rk]['p'],2),round(MC[nm,shr,rk]['f'],2),MC[nm,shr,rk]['m'] and round(MC[nm,shr,rk]['m'])) for rk in (.1,.15,.25,.35)})
for t,f in (('0','pre0'),('05','pre'),('1','pre1')):
    d=load('v50/'+f,'NAS100 trước giờ mở cửa','NAS100');V['S5']['NAS100 trước giờ mở cửa',t]=stat(d[d.kind=='THAT']);print(t,round(V['S5']['NAS100 trước giờ mở cửa',t]['avg'],3))
# đổi tên bộ 4.10 vì không còn là đề xuất
P=dict(V['P5']);P['Bản 4.10: bộ 5 biểu đồ']=P.pop('Bản 4.10: bộ 5 biểu đồ (đề xuất)');P.update({k:v for k,v in V['P6'].items() if k.startswith('Bản 5')})
V.update(P=P,S=V['S5'],MC={**V['MC5'],**MC},BC={**V['BC5'],**BC});pickle.dump(V,open(P_+'v7.pkl','wb'))
a=pd.read_pickle(P_+'tr5.pkl');b=pd.read_pickle(P_+'tr6.pkl');b=b[b.model=='NAS100 trước giờ mở cửa'];pd.concat([a,b]).to_pickle(P_+'tr7.pkl');print(len(a),len(b))

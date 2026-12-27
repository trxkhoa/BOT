# Gộp các mô hình: t gộp = căn tổng bình phương; so các quy tắc chọn mục tiêu, "để yên", đóng cuối phiên
from Q import *
OA={'Vàng phá vùng Á':'Vàng phá vùng Á (Oanda)','NAS100 vùng nhiễu':'NAS100 vùng nhiễu (Oanda)','NAS100 trước giờ mở cửa':'NAS100 trước giờ mở cửa (Oanda)','NAS100 ICT 10h':'NAS100 ICT 10h (Oanda)','SP500 ICT 10h':'SP500 ICT 10h (Oanda)','Vàng SMC2':'Vàng SMC2 (Oanda)','Vàng SMC3':'Vàng SMC3 (Oanda)','NAS100 SMC1':'NAS100 SMC1 (Oanda)','SP500 SMC1 mua':'SP500 SMC1 mua (Oanda)'}
def reach(P,d,risk,cls,m,k,fb,far=True):
    """mục tiêu trong tầm với: mức xa nhất (hoặc gần nhất) thuộc cls, cách ít nhất m R, không vượt quá k biên độ ngày tính từ đáy/đỉnh phiên"""
    dr=d.dir.values;p=d.plan.values;adr=d.adr.values;base=np.where(dr>0,d.sl_,d.sh);o=np.full(len(d),np.nan)
    for q in range(len(d)):
        lim=base[q]+dr[q]*k*adr[q];c=[lv for lv,z in P[q] if z in cls and dr[q]*(lv-p[q])>=m*risk[q] and dr[q]*(lv-lim)<=0]
        if c: o[q]=c[-1] if far else c[0]
    mis=np.isnan(o);return np.where(mis,fb,o),mis
def alltp(P,d,risk,tp):
    TP={'v5.30':tp};mi={'v5.30':0}
    for c,l in (('D','DW'),('W','W'),('H','DWH')):
        for m in (1,2,3,4,5,6,8):
            TP[f'{c} gần ≥{m}R'],x=pick(P,d,risk,l,m,fb=tp);mi[f'{c} gần ≥{m}R']=x.mean()
    for c,l in (('D','DW'),('H','DWH')):
        for m in (1,2,3):
            for k in (1,1.5,2,2.5): TP[f'{c} xa ≥{m}R ≤{k:g}ADR'],x=reach(P,d,risk,l,m,k,tp);mi[f'{c} xa ≥{m}R ≤{k:g}ADR']=x.mean()
    TP['D gần ≥3R -2%'],_=pick(P,d,risk,'DW',3,off=.02,fb=tp);TP['D gần ≥3R -5%'],_=pick(P,d,risk,'DW',3,off=.05,fb=tp);mi['D gần ≥3R -2%']=mi['D gần ≥3R -5%']=0
    return TP,mi
def one(nm,cfg):
    NOW.setdefault(nm,cfg);d,s,bp,em,t,sl,tp,risk=setup(nm)
    if 'nhiễu' in nm: t=day_end(d,s)      # để yên: không thoát khi giá quay lại vùng
    P=pools(d,s);TP,mi=alltp(P,d,risk,tp);r,h,n=eng(s,d,{'x':sl},TP,bp,em=em,be={'yên':(0,0)},tend=t);return d,risk,TP,mi,r[:,0,0],h[:,0,0],n
if __name__=='__main__':
    A={}
    for nm in list(NOW):
        A[nm]=one(nm,NOW[nm])
        if nm in OA: A[OA[nm]]=one(OA[nm],NOW[nm])
    pickle.dump({k:(v[0].drop(columns='lad'),v[1],v[2],v[3],v[4],v[5].astype('i1'),v[6]) for k,v in A.items()},open('q2.pkl','wb'))
    base=[n for n in A if 'Oanda' not in n];n=A[base[0]][6];ks=[k for k in n if k in A[base[0]][3] or k in('Không TP','2R','3R','4R','6R')]
    print('%-22s'%'quy tắc','t gộp | 10-18 | 19-26 | Oanda |',' '.join('%-10s'%x[-10:] for x in base))
    for k in ks:
        g=lambda ns,f:(sum(max(tst(A[x][4][:,n.index(k)][f(A[x][0].y.values)]),0)**2 for x in ns))**.5
        print('%-22s'%k,'%5.2f | %5.2f | %5.2f | %5.2f |'%(g(base,lambda y:y>0),g(base,lambda y:y<=2018),g(base,lambda y:y>=2019),g([x for x in A if 'Oanda' in x],lambda y:y>0)),' '.join('%+.2f/%4.1f'%(A[x][4][:,n.index(k)].mean(),tst(A[x][4][:,n.index(k)])) for x in base))

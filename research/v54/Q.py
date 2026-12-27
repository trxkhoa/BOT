# Bản đồ thanh khoản và cách "đặt rồi để yên"
from near_cfg import *
def h1(s):
    a=bars(s);k=a['t']//3600;i=np.flatnonzero(np.r_[True,k[1:]!=k[:-1]]);return k[i]*3600,np.maximum.reduceat(a['h'],i),np.minimum.reduceat(a['l'],i)
def pools(d,s,days=60,h1n=240):
    """mỗi lệnh: danh sách mức thanh khoản chưa bị quét ở phía lệnh, gần tới xa. D = đỉnh/đáy ngày, H = swing H1, W = đỉnh/đáy tuần, E = đỉnh/đáy bằng nhau"""
    a=bars(s);S=sess(s);S=S[S.n>=300].reset_index(drop=True);sid=S.sid.values;H=S.h.values;L=S.l.values;T1=S.t1.values
    ht,hh,hl=h1(s);wk=(pd.to_datetime(sid,unit='D')+pd.Timedelta(days=0)).isocalendar().week.values.astype(int)+100*pd.to_datetime(sid,unit='D').isocalendar().year.values.astype(int)
    out=[]
    for q in range(len(d)):
        dr=d.dir.values[q];t=d.t.values[q];p=d.plan.values[q];z=np.searchsorted(sid,d.sid.values[q]);top=max(d.sh.values[q],p) if dr>0 else min(d.sl_.values[q],p);R=[]
        # ngày: bậc thang các đỉnh cao dần chưa bị vượt
        m=top;b0=max(z-days,0);v=(H if dr>0 else -L)[b0:z][::-1];m=dr*top
        if len(v):
            cm=np.maximum.accumulate(np.r_[m,v]);nw=v>cm[:-1];idx=z-1-np.flatnonzero(nw)
            for j,x in zip(idx,v[nw]):
                w=wk[j];same=(wk[b0:z]==w);iw=(v.max() if False else (H if dr>0 else -L)[b0:z][same].max())==x and w!=wk[min(z,len(wk)-1)]
                R.append((dr*x,'W' if iw else 'D'))
        # swing H1 chưa bị quét, 3 nến mỗi bên, trong 240 giờ gần nhất
        j=np.searchsorted(ht,t//3600*3600);x=(hh if dr>0 else -hl)[max(j-h1n,0):j]
        if len(x)>8:
            c=x[3:-3];sw=(c>x[2:-4])&(c>x[1:-5])&(c>x[:-6])&(c>=x[4:-2])&(c>=x[5:-1])&(c>=x[6:]);ii=np.flatnonzero(sw)+3;suf=np.maximum.accumulate(x[::-1])[::-1]
            lv=[x[i] for i in ii if x[i]>=suf[min(i+1,len(x)-1)] and x[i]>dr*top]
            R+= [(dr*y,'H') for y in lv]
            # đỉnh bằng nhau: hai swing lệch dưới 3% biên độ ngày
            adr=d.adr.values[q];al=np.sort([x[i] for i in ii if x[i]>dr*top])
            for y0,y1 in zip(al[:-1],al[1:]):
                if y1-y0<.03*adr: R.append((dr*y1,'E'))
        R.sort(key=lambda u:dr*u[0]);out.append(R)
    return out
def pick(P,d,risk,cls,m,off=0.,fb=None):
    """mức đầu tiên thuộc nhóm cls cách entry từ m lần R; off = đặt trước mức đó (x biên độ ngày)"""
    dr=d.dir.values;p=d.plan.values;adr=d.adr.values;o=np.full(len(d),np.nan)
    for q in range(len(d)):
        for lv,c in P[q]:
            if c in cls and dr[q]*(lv-p[q])-off*adr[q]>=m*risk[q]: o[q]=lv-dr[q]*off*adr[q];break
    mis=np.isnan(o)
    if fb is not None: o=np.where(mis,fb,o)
    return o,mis
def setup(nm):
    d,s,bp,em,t,S,T=get(nm);sl=S[NOW[nm][0]];tp=T.get(NOW[nm][2]);risk=abs(d.plan.values-sl)
    if tp is None: tp=d.plan.values+d.dir.values*float(NOW[nm][2][:-1])*risk
    k=d.plan.values+d.dir.values*risk;tp=np.where(d.dir.values*(tp-k)<0,k,tp);return d,s,bp,em,t,sl,tp,risk

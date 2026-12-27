from b1 import *
T=np.dtype([('t','<i8'),('o','<f8'),('h','<f8'),('l','<f8'),('c','<f8'),('sid','<i4'),('mod','<i2'),('dow','<i2')])
_C={}
def ctx(s):
    f=f'c_{s}.npz'
    if s in _C: return _C[s]
    if os.path.exists(f): _C[s]=dict(np.load(f));return _C[s]
    a=np.fromfile(f'../ict/{s}.bin',dtype=T);n=len(a);r=(a['mod'].astype(int)-1080)%1440;sid=a['sid']
    st_=np.r_[0,np.flatnonzero(np.diff(sid))+1];en=np.r_[st_[1:],n];D=len(st_);k=np.repeat(np.arange(D),en-st_)
    def rg(r0,r1):  # dinh/day trong khung [r0,r1) phut tu 18:00
        m=(r>=r0)&(r<r1);h=np.full(D,-np.inf);l=np.full(D,np.inf);np.maximum.at(h,k[m],a['h'][m]);np.minimum.at(l,k[m],a['l'][m]);return h,l
    def op(r0):
        m=np.flatnonzero((r>=r0)&(r<r0+60));o=np.full(D,np.nan);kk=k[m][::-1];o[kk]=a['o'][m][::-1];return o
    ah,al=rg(120,360);oh,ol=rg(0,930);ph,pl=rg(870,930);dh,dl=rg(0,1380);lh,ll=rg(480,660)
    full=(en-st_)>=300;pdh=np.full(D,np.nan);pdl=pdh.copy();pdc=pdh.copy();last=-1
    cl=a['c'][en-1]
    for d in range(D):
        if last>=0: pdh[d],pdl[d],pdc[d]=dh[last],dl[last],cl[last]
        if full[d]: last=d
    # dinh/day chay trong phien, twap
    rh=np.empty(n);rl=np.empty(n)
    for d in range(D): rh[st_[d]:en[d]]=np.maximum.accumulate(a['h'][st_[d]:en[d]]);rl[st_[d]:en[d]]=np.minimum.accumulate(a['l'][st_[d]:en[d]])
    _C[s]=dict(t=a['t'],k=k,r=r,c=a['c'],o=a['o'],rh=rh,rl=rl,ah=ah,al=al,oh=oh,ol=ol,ph=ph,pl=pl,pdh=pdh,pdl=pdl,pdc=pdc,mid=op(360),o930=op(930),o18=op(0),lh=lh,ll=ll,sid=sid[st_])
    np.savez(f,**_C[s]);return _C[s]
def add(d,s):
    c=ctx(s);i=np.searchsorted(c['t'],d.t.values);i1=np.maximum(i-1,0);k=c['k'][i];p=c['o'][i];dr=d.dir.values
    side=lambda hi,lo:np.where(p>hi,1,np.where(p<lo,-1,0))*dr
    d=d.copy();r=c['r'][i]
    d['xa']=np.where(r>=360,side(c['ah'][k],c['al'][k]),0);d['xo']=np.where(r>=930,side(c['oh'][k],c['ol'][k]),0);d['xp']=np.where(r>=930,side(c['ph'][k],c['pl'][k]),0);d['xd']=side(c['pdh'][k],c['pdl'][k]);d['xm']=np.where(r>=360,np.sign(p-c['mid'][k])*dr,0);d['x9']=np.where(r>=930,np.sign(p-c['o930'][k])*dr,0);d['xc']=np.sign(p-c['pdc'][k])*dr;d['xs']=np.sign(p-c['o18'][k])*dr
    # da pha vung A theo huong lenh truoc do trong phien
    hb=c['rh'][i1]>c['ah'][k];lb=c['rl'][i1]<c['al'][k];d['ab']=np.where(r>=360,np.where(dr>0,hb&~lb,lb&~hb),0)
    d['pz']=(p-(c['pdh'][k]+c['pdl'][k])/2)*dr  # >0: mua o nua tren (premium)
    return d

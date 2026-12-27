import numpy as np,pandas as pd,subprocess,os,pickle
E2='/home/claude/data/ea2/';IC='/home/claude/data/ict/'
DT=[('t','<i8'),('o','<f8'),('h','<f8'),('l','<f8'),('c','<f8'),('sid','<i4'),('mod','<i2'),('dow','<i2')]
def ts(x): return (pd.to_datetime(x,format='%Y.%m.%d %H:%M').astype('int64')//10**9 if False else pd.to_datetime(x,format='%Y.%m.%d %H:%M').values.astype('datetime64[s]').astype('int64'))
def load(fn,kinds=('THAT',)):
    A={};R=[]
    for l in open(E2+fn+'.csv',encoding='utf-8-sig'):
        p=l.rstrip('\r\n').split(';')
        if p[0]=='PHANTICH': A[p[1]]=p
        elif p[0]=='KETQUA' and p[4] in kinds and p[1] in A: R.append((A[p[1]],p))
    d=pd.DataFrame([dict(id=a[1],sig=a[2],c1h=float(a[13]),c1l=float(a[14]),c2o=float(a[15]),c2h=float(a[16]),c2l=float(a[17]),c2c=float(a[18]),cisd=float(a[19]),plan=float(a[20]),sl0=float(a[21]),type=int(a[25]),R=float(r[3]),tin=r[5],tout=r[6],fill=float(r[7]),px=float(r[8]),how=r[9],mfe=float(r[10]),lean=a[28] if len(a)>28 else '') for a,r in R])
    d['dir']=np.where(d.id.str.endswith('-M'),1,-1);d['t']=ts(d.tin);d['te']=ts(d.tout);d['y']=pd.to_datetime(d.tin,format='%Y.%m.%d %H:%M').dt.year
    return d
_B={}
def bars(s):
    if s not in _B: _B.clear();_B[s]=np.fromfile(IC+s+'.bin',dtype=DT)
    return _B[s]
def sess(s):
    f=f'/tmp/sess_{s}.pkl'
    if os.path.exists(f): return pd.read_pickle(f)
    a=bars(s);d=pd.DataFrame(dict(sid=a['sid'],h=a['h'],l=a['l'],c=a['c'],t=a['t']));g=d.groupby('sid');x=pd.DataFrame(dict(h=g.h.max(),l=g.l.min(),c=g.c.last(),n=g.size(),t0=g.t.first(),t1=g.t.last())).reset_index();x.to_pickle(f);return x
RK=[1,1.5,2,2.5,3,4,5,6,8,10,15,20];LQ=[1,1.5,2,3,4,5,6,8]
KA=[.75,1,1.25,1.5,2,2.5,3];KE=[.3,.5,.75,1,1.25,1.5,2]
BE={'Không dời':(0,0),'Về entry 1R':(1,.05),'Về entry 1,5R':(1.5,.05),'Về entry 2R':(2,.05),'Về entry 3R':(3,.05),'Chạy theo 1R':(1,101),'Chạy theo 1,5R':(1.5,101.5),'Chạy theo 2R':(2,102),'Chạy theo 3R':(3,103)}
NL=14
def feat(d,s):
    a=bars(s);S=sess(s);S=S[S.n>=300].reset_index(drop=True);sid=S.sid.values;H=S.h.values;L=S.l.values;d=d.copy().reset_index(drop=True)
    i=np.searchsorted(a['t'],d.t.values);i=np.clip(i,0,len(a)-1);o=[]
    rng=(S.h-S.l).values
    for q in range(len(d)):
        k=i[q];sd=a['sid'][k];j=k
        j=np.searchsorted(a['sid'],sd) if False else k-min(k,1500)
        w=a[j:k+1];w=w[w['sid']==sd];w0=w[:-1] if len(w)>1 else w
        sh,sl=w0['h'].max(),w0['l'].min();asw=w0[(w0['mod']>=1200)];ah,al=(asw['h'].max(),asw['l'].min()) if len(asw) else (np.nan,np.nan)
        z=np.searchsorted(sid,sd);x=dict(sh=sh,sl_=sl,ah=ah,al=al,sid=sd)
        if z<15: x.update(pdh=np.nan,pdl=np.nan,adr=np.nan);x['lad']=[np.nan]*NL;o.append(x);continue
        x['pdh'],x['pdl']=H[z-1],L[z-1];x['adr']=rng[z-14:z].mean();dr=d.dir[q];top=max(sh,d.plan[q]) if dr>0 else min(sl,d.plan[q]);lad=[]
        for b in range(z-1,max(z-61,-1),-1):
            v=H[b] if dr>0 else L[b]
            if dr*(v-top)>0: lad.append(v);top=v
            if len(lad)==NL-5: break
        base=sl if dr>0 else sh
        for m in (1,1.5,2,3,4):
            v=base+dr*m*x['adr']
            if dr*(v-top)>0: lad.append(v);top=v
        x['lad']=(lad+[np.nan]*NL)[:NL];x['nliq']=len(lad);o.append(x)
    return pd.concat([d,pd.DataFrame(o)],axis=1)
def eng(s,d,SL,TPA,bp,sb=.5,em=2,be=None,tend=None):
    """SL: dict tên->mảng giá; TPA: dict tên->mảng giá. Trả về mảng R [lệnh, SL, BE, TP] và cách thoát"""
    be=be or BE;N=len(d);nS=len(SL);nA=len(TPA);lad=np.array(d.lad.tolist(),float)
    hd=np.array([N,nS,len(be),nA,len(RK),len(LQ),NL,0],'<i4');M=np.column_stack([d.t.values.astype(float),tend.astype(float),d.dir.values,d.fill.values,d.plan.values,np.full(N,bp),np.full(N,sb),np.full(N,em)]+list(SL.values())+list(TPA.values())+[lad]).astype('<f8')
    f=f'/tmp/tp_{os.getpid()}'
    with open(f+'.i','wb') as g: g.write(hd.tobytes());g.write(np.array(list(be.values()),'<f8').tobytes());g.write(np.array(RK,'<f8').tobytes());g.write(np.array(LQ,'<f8').tobytes());g.write(M.tobytes())
    r=subprocess.run(['/home/claude/data/tp/tpx',IC+s+'.bin',f+'.i',f+'.o']);assert r.returncode==0
    nT=1+nA+len(RK)+len(LQ);x=np.fromfile(f+'.o','<f4').reshape(N,nS,len(be),nT,2);os.remove(f+'.i');os.remove(f+'.o')
    names=['Không TP']+list(TPA)+[f'{k}R' for k in RK]+[f'Thanh khoản ≥{k}R' for k in LQ]
    return x[...,0],x[...,1],names
def day_end(d,s,mod=955):
    """giây UTC của giờ đóng (mod phút New York) trong phiên của lệnh; hết phiên sớm thì engine dừng ở nến cuối"""
    a=bars(s);S=sess(s).set_index('sid');i=np.clip(np.searchsorted(a['t'],d.t.values),0,len(a)-1);m=a['mod'][i].astype(int);rem=(mod-m)%1440;return a['t'][i]+rem*60
def tst(r): return r.mean()/r.std()*len(r)**.5 if len(r)>5 and r.std()>0 else 0

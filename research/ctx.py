from cl import *
from d3 import N
from numpy.lib.stride_tricks import sliding_window_view as sw
DT=[('t','<i8'),('o','<f8'),('h','<f8'),('l','<f8'),('c','<f8'),('sid','<i4'),('mod','<i2'),('dow','<i2')]
def bars(sym,real=False):
    a=np.fromfile(sym+'.bin',dtype=DT);rg=a['h']-a['l']
    v=np.fromfile(sym+'.v',dtype='float32').astype(float) if real else rg
    return a,v
def agg(a,v,tf):
    k=a['t']//(tf*60);i=np.r_[0,np.flatnonzero(np.diff(k))+1];e=np.r_[i[1:],len(a)]
    sg=np.sign(a['c']-a['o']);d=pd.DataFrame(dict(t0=k[i]*tf*60,t1=(k[i]+1)*tf*60,o=a['o'][i],c=a['c'][e-1],h=np.maximum.reduceat(a['h'],i),l=np.minimum.reduceat(a['l'],i),v=np.add.reduceat(v,i),d=np.add.reduceat(v*sg,i)))
    d['vr']=d.v/d.v.rolling(20).mean().shift(1);d['dl']=np.where(d.v>0,d.d/d.v,0);r=(d.h-d.l);d['cp']=np.where(r>0,(d.c-d.l)/r,.5);return d
def htf(a,H,off=1020):
    r=(a['mod']-off+1440)%1440;k=(a['t']//60-r)//1440*100+r//H;i=np.r_[0,np.flatnonzero(np.diff(k))+1];e=np.r_[i[1:],len(a)]
    d=pd.DataFrame(dict(t0=a['t'][i],t1=a['t'][e-1]+60,o=a['o'][i],c=a['c'][e-1],h=np.maximum.reduceat(a['h'],i),l=np.minimum.reduceat(a['l'],i),n=e-i));d=d[d.n>=H*.4].reset_index(drop=True)
    p=d.shift(1);u=d.h>p.h;w=d.l<p.l
    d['crt']=np.where(w&~u&(d.c>p.l)&(d.c<p.h),1,np.where(u&~w&(d.c<p.h)&(d.c>p.l),-1,0));d['brk']=np.where(d.c>p.h,1,np.where(d.c<p.l,-1,0));return d
def ctx(tr,a,v):
    """tr: t (giay vao lenh), dir. Them dac trung CRT, ABS chi dung du lieu truoc luc vao."""
    tr=tr.sort_values('t').reset_index(drop=True).copy();t=tr.t.values;s=tr.dir.values
    for H,n in ((1440,'d1'),(240,'h4'),(60,'h1')):
        h=htf(a,H);j=np.searchsorted(h.t1.values,t,side='right')-1;ok=j>=1;j=np.maximum(j,0)
        tr[n+'_crt']=np.where(ok,h.crt.values[j]*s,0);tr[n+'_brk']=np.where(ok,h.brk.values[j]*s,0)
    for tf in (5,15):
        m=agg(a,v,tf);j=np.searchsorted(m.t1.values,t,side='right')-1;j=np.maximum(j,30)
        tr[f'vr{tf}']=m.vr.values[j];tr[f'dl{tf}']=m.dl.values[j]*s;cp=m.cp.values
        tr[f'cp{tf}']=np.where(s>0,cp[j],1-cp[j])
        # hap thu trong K nen gan nhat: KL>=1.5, delta mot phia nhung dong o nua nguoc lai
        bull=(m.vr.values>=1.5)&(m.dl.values<0)&(cp>=.5);bear=(m.vr.values>=1.5)&(m.dl.values>0)&(cp<=.5);K=12 if tf==5 else 4
        B=pd.Series(bull).rolling(K).max().values[j];E=pd.Series(bear).rolling(K).max().values[j]
        tr[f'absF{tf}']=np.where(s>0,B,E)>0;tr[f'absA{tf}']=np.where(s>0,E,B)>0
        pth=pd.Series(m.h-m.l).rolling(K).sum().values[j];net=(m.c.values[j]-m.o.values[np.maximum(j-K+1,0)])*s;tr[f'eff{tf}']=net/pth
    return tr
A_=dict(r0=1200,r1=0,mode=1,sl=0)
def trades():
    T={};R=pd.read_pickle('../ea2/tr3.pkl');R=R[R.kind=='THAT']
    T['Vàng phá Á']=('xau',D1('xau',bp=.5,slip=.5,**A_));T['JPY phá Á']=('jpy',D1('jpy',bp=.7,slip=.5,**A_));T['NAS nhiễu']=('nas',N('nas',bp=.5,slip=.5,fa=.3))
    for m,s in (('NAS100 ICT 10h','nas'),('SP500 ICT 10h','spx')):
        d=R[R.model==m].copy();d['t']=(pd.to_datetime(d.tin,format='%Y.%m.%d %H:%M')-pd.Timestamp(0)).dt.total_seconds().astype('int64');d['rt']=d.R;d['sid']=d.day.map(lambda x:(x-pd.Timestamp(0)).days);T[m]=(s,d[['t','dir','rt','sid','y']])
    return T
def f3(d,c='rt'):
    return ' '.join('%+.3f(%4d)'%(x[c].mean(),len(x)) if len(x)>=15 else '    -       ' for x in (d[(d.y>=a)&(d.y<=b)] for a,b in ((2005,2009),(2010,2018),(2019,2022),(2023,2026))))+' | %+.3f t%+.1f'%(st(d,c)[1:] if len(d)>=20 else (np.nan,np.nan))
def table(d):
    L=[('Tất cả',d.rt>-99)]
    for h in ('d1','h4','h1'):
        L+=[(f'CRT {h} thuận',d[h+'_crt']>0),(f'CRT {h} ngược',d[h+'_crt']<0),(f'{h} đóng phá thuận',d[h+'_brk']>0),(f'{h} đóng phá ngược',d[h+'_brk']<0)]
    for tf in (5,15): L+=[(f'ABS{tf} ủng hộ',d[f'absF{tf}']),(f'ABS{tf} chống',d[f'absA{tf}']),(f'KL{tf}>=1.5',d[f'vr{tf}']>=1.5),(f'KL{tf}<0.8',d[f'vr{tf}']<.8),(f'delta{tf} thuận',d[f'dl{tf}']>.2),(f'delta{tf} ngược',d[f'dl{tf}']<-.2)]
    return L
if __name__=='__main__':
    X={}
    for n,(s,d) in trades().items():
        a,v=bars(s);X[n]=ctx(d,a,v)
    a,v=bars('vxau',True);X['Vàng Oanda (KL thật)']=ctx(D1('vxau',bp=.5,slip=.5,**A_),a,v)
    a,v=bars('vej',True);X['EURJPY Oanda (KL thật)']=ctx(D1('vej',bp=1,slip=.5,**A_),a,v)
    a,v=bars('vnas',True);X['NAS nhiễu Oanda (KL thật)']=ctx(N('vnas',bp=1,slip=.5,fa=.3),a,v)
    pd.to_pickle(X,'ctx.pkl')
    for n,d in X.items():
        print('#####',n,'giai đoạn 05-09 / 10-18 / 19-22 / 23-26')
        for l,m in table(d): print(f'  {l:22s}',f3(d[m]))

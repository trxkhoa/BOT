# (1) thoat khi hap thu chong lai sau khi vao, (2) dao chieu CRT tren vung A (co/khong ABS), (3) cho cu pha dung chieu D1
from ctx import *
from numba import njit
@njit(cache=True)
def walk(o,h,l,c,mod,sid,i0,d,ep,sl,sp,sx,flat):
    R=d*(ep-sl)
    for y in range(i0,len(o)):
        ad=0. if d>0 else sp[y]
        hi=h[y]+ad;lo=l[y]+ad;op=o[y]+ad
        if (mod[y]>=flat and mod[y]<1080) or sid[y]!=sid[i0]: return d*(op-ep)/R,y
        if (d>0 and lo<=sl) or (d<0 and hi>=sl):
            px=sl if y==i0 else (min(sl,op) if d>0 else max(sl,op));return d*(px-d*sx[y]-ep)/R,y
    return 0.,len(o)-1
def setup(s,bp,slip=.5):
    a,v=bars(s,s.startswith('v'));return a,v,a['o']*bp/1e4,a['o']*slip/1e4
def run(s,bp,name):
    a,v,sp,sx=setup(s,bp);d=D1(s,bp=bp,slip=.5,**A_).sort_values('t').reset_index(drop=True);h1=htf(a,1440,1080)
    t=a['t'];i0=np.searchsorted(t,d.t.values)
    for tf in (5,15):
        m=agg(a,v,tf);m0=m.t0.values;t1=m.t1.values;out=[];fade=[]
        for k in range(len(d)):
            s_=d.dir[k];ep=d.entry[k];R=d.risk[k];sl=ep-s_*R;edge=ep-s_*0 # muc pha ~ gia vao
            ed=ep-(sp[i0[k]] if s_>0 else 0)-s_*sx[i0[k]]
            j=np.searchsorted(m0,d.t.values[k],side='right')
            for q in range(j,j+int(240/tf)):
                if q>=len(m) or t1[q]>d.te.values[k]: break
                if (m.c.values[q]-ed)*s_<0:
                    cp=m.cp.values[q];cl=cp<=.5 if s_>0 else cp>=.5
                    ab=(m.vr.values[q]>=1.5)&(m.dl.values[q]*s_>0)&cl
                    # hap thu trong 3 nen gan day
                    ab2=any((m.vr.values[z]>=1.5) and (m.dl.values[z]*s_>0) for z in range(max(j-1,q-2),q+1))
                    i=np.searchsorted(t,t1[q])
                    if i>=len(t): break
                    now=s_*(a['o'][i]+(0 if s_>0 else sp[i])-ep)/R
                    out.append((d.y[k],d.rt[k]-now,now,ab,ab2,(q-j)*tf))
                    # dao chieu: SL o cuc tri tu luc pha
                    ii=slice(i0[k],i);ex=a['h'][ii].max() if s_>0 else a['l'][ii].min();f=-s_;e2=a['o'][i]+(sp[i] if f>0 else 0)+f*sx[i];sl2=ex+(sp[i] if f<0 else 0)
                    if f*(e2-sl2)>0 and a['mod'][i]<945:
                        r,_=walk(a['o'],a['h'],a['l'],a['c'],a['mod'],a['sid'],i,f,e2,sl2,sp,sx,955);fade.append((d.y[k],d.sid[k],r,ab,ab2))
                    break
        O=pd.DataFrame(out,columns='y rt now ab ab2 w'.split());O['sid']=range(len(O));F_=pd.DataFrame(fade,columns='y sid rt ab ab2'.split())
        print(f'{name} M{tf}: giữ tiếp sau khi nến đóng lại trong vùng (âm = nên thoát)',f3(O),'| có ABS nến đó',f3(O[O.ab]),'| ABS 3 nến',f3(O[O.ab2]))
        print(f'   vào NGƯỢC theo CRT trên vùng Á',f3(F_),'| có ABS',f3(F_[F_.ab]),'| ABS 3 nến',f3(F_[F_.ab2]))
if __name__=='__main__':
    for s,bp,n in (('xau',.5,'Vàng'),('vxau',.5,'Vàng Oanda KL thật'),('jpy',.7,'USDJPY'),('vej',1,'EURJPY KL thật')): run(s,bp,n)

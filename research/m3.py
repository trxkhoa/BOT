from m1 import *
def feat(s,fa=.3,bp=.5):
    d=N(s,bp=bp,slip=.5,fa=fa).sort_values('t').reset_index(drop=True);a,v=bars(s);h=htf(a,1440,1080)
    g=a.groupby('sid') if hasattr(a,'groupby') else None
    A=pd.DataFrame({k:np.asarray(a[k]) for k in ('t','o','h','l','c','sid','mod')});rth=A[(A['mod']>=570)&(A['mod']<960)];G=rth.groupby('sid');R=pd.DataFrame(dict(o=G.o.first(),c=G.c.last(),h=G.h.max(),l=G.l.min()))
    S=A.groupby('sid');R['H']=S.h.max();R['L']=S.l.min();R['atr']=(R.H-R.L).shift(1).rolling(14).mean();R['atr100']=(R.H-R.L).shift(1).rolling(100).mean();R['pc']=R.c.shift(1);R['pc2']=R.c.shift(2);R['po']=R.o.shift(1);R['ma20']=R.c.shift(1).rolling(20).mean();R['ma100']=R.c.shift(1).rolling(100).mean();R['ph']=R.h.shift(1);R['pl']=R.l.shift(1);R['pr1']=(R.H-R.L).shift(1)
    on=A[(A['mod']>=1080)|(A['mod']<570)].groupby('sid');R['onr']=on.h.max()-on.l.min()
    f30=rth[rth['mod']<600].groupby('sid');R['r30']=f30.h.max()-f30.l.min()
    d=d.join(R,on='sid');u=d.dir
    j=np.maximum(np.searchsorted(h.t1.values,d.t.values,side='right')-1,0);b=h.brk.values[j]*u
    F={}
    F['gap thuận']=(d.o-d.pc)*u>0;F['gap >0.2ATR thuận']=(d.o-d.pc)*u>.2*d.atr;F['gap ngược >0.2ATR']=(d.o-d.pc)*u<-.2*d.atr
    F['D1 phá thuận']=b>0;F['D1 phá ngược']=b<0;F['vào 10:00']=d['mod']<=600;F['vào sau 12:00']=d['mod']>=720
    F['mua']=u>0;F['thuận MA20']=(d.pc-d.ma20)*u>0;F['thuận MA100']=(d.pc-d.ma100)*u>0;F['ngày trước thuận']=(d.pc-d.pc2)*u>0;F['RTH trước thuận']=(d.pc-d.po)*u>0
    F['ATR tăng (14>100)']=d.atr>d.atr100;F['ATR14/100>1.3']=d.atr>1.3*d.atr100;F['30p đầu >0.5ATR']=d.r30>.5*d.atr;F['đêm hẹp <0.35ATR']=d.onr<.35*d.atr;F['hôm trước hẹp <0.7ATR']=d.pr1<.7*d.atr
    F['vượt đỉnh/đáy RTH hôm trước']=np.where(u>0,d.entry>d.ph,d.entry<d.pl).astype(bool);F['T2']=d.dow==1;F['T3']=d.dow==2;F['T4']=d.dow==3;F['T5']=d.dow==4;F['T6']=d.dow==5;F['đi từ open >0.3ATR']=(d.entry-d.o)*u>.3*d.atr
    d['x']=d.rt;return d,F
if __name__=='__main__':
    X={s:feat(s,bp=bp) for s,bp in (('nas',.5),('vnas',.5),('spx',.7),('vspx',.7))}
    def g(d,m,a,b): x=d[m&(d.y>=a)&(d.y<=b)].rt;return f'{x.mean():+.2f}' if len(x)>=25 else '  -  '
    print(f"{'bộ lọc':30s} tỷ lệ | NAS 10-18 19-22 23-26 t | còn lại 10-18 19-22 23-26 | Oanda 05-09 10-18 19-20 | SPX 10-18 19-22 23-26")
    for k in X['nas'][1]:
        d,F=X['nas'];m=F[k];e,Fe=X['vnas'];q,Fq=X['spx'];r=d[m].rt
        print(f'{k:30s} {m.mean():4.0%} |',g(d,m,2010,2018),g(d,m,2019,2022),g(d,m,2023,2026),f't{r.mean()/r.std()*len(r)**.5:+.1f} |',g(d,~m,2010,2018),g(d,~m,2019,2022),g(d,~m,2023,2026),'|',g(e,Fe[k],2005,2009),g(e,Fe[k],2010,2018),g(e,Fe[k],2019,2020),'|',g(q,Fq[k],2010,2018),g(q,Fq[k],2019,2022),g(q,Fq[k],2023,2026))

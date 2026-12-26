from cl import *
P1=((2005,2011),(2012,2015),(2016,2020))
def G(d,c='r2'):
    d=d[d[c].notna()];n,m,t=st(d,c) if len(d)>20 else (len(d),np.nan,np.nan)
    return ' '.join('%+.3f'%x[c].mean() if len(x)>=25 else '  -  ' for x in (d[(d.y>=a)&(d.y<=b)] for a,b in P1))+f' | n{n} {m:+.3f} t{t:+.1f}'
S5=('vxau','vnas','vspx','vrut','vej')
def pool(**p): return pd.concat([CR(s,bp=BP.get(s,1),**p) for s in S5],ignore_index=True)
if __name__=='__main__':
    for H,mode,tf in ((240,0,15),(240,1,15),(240,1,5),(240,2,15),(1440,1,15),(1440,1,5),(1440,3,15),(60,1,5)):
        d=pool(H=H,mode=mode,tf=tf);print(f'##### H{H} mode{mode} tf{tf}')
        for c in ('r2','rt','ropp'):
            print(' ',c,'tất cả      ',G(d,c))
            for nm,m in (('KL>=1.5TB',d.vr>=1.5),('KL>=2.5TB',d.vr>=2.5),('KL<1',d.vr<1),('delta ngược (hấp thụ)',d.dl<-.1),('delta thuận',d.dl>.1),('ABS: KL>=1.5, delta ngược',(d.vr>=1.5)&(d.dl<0)),('ABS + đóng nửa trên',(d.vr>=1.5)&(d.dl<0)&(d.cp>=.5)),('ABS mạnh KL>=2.5',(d.vr>=2.5)&(d.dl<0)),('ABS + tại PDH/PDL',(d.vr>=1.5)&(d.dl<0)&(d.pdx==1)),('nến đóng >=0.7',d.cp>=.7)):
                print('   ',f'{nm:27s}',G(d[m],c))

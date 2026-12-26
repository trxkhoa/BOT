from dl import *
def N(sym,**p):
    k=hashlib.md5(('n'+sym+str(sorted(p.items()))).encode()).hexdigest()[:12];o=f'/tmp/n_{k}.csv'
    subprocess.run(['./noise',sym+'.bin','out='+o]+[f'{a}={b}' for a,b in p.items()],check=True);d=pd.read_csv(o);os.remove(o);d['y']=pd.to_datetime(d.t,unit='s').dt.year;return d
f=lambda d,c='rt':'/'.join('%+.3f'%d[(d.y>=a)&(d.y<=z)][c].mean() for a,z in ((2010,2018),(2019,2022),(2023,2026)))+' t%+.1f'%st(d,c)[2]
if __name__=='__main__':
    for s in ('nas','spx','xau'):
        for p in (dict(fa=.2),dict(fa=.3),dict(fa=.5),dict(fa=.3,trail=0),dict(fa=.3,max=9),dict(fa=.3,vm=.5),dict(fa=.3,step=5),dict(fa=.3,step=60)):
            d=N(s,bp=C[s],**p);print('vùng nhiễu',s,p,f(d),'n',len(d))
    print('ngẫu nhiên',f(N('rnas',bp=0,fa=.3)),f(N('rn11',bp=0,fa=.3)))
    print('--- lân cận: theo nến đầu, thoát 15:55 (rt) và TP')
    for s,rs in (('nas',(575,580,585,590,600,615,630,645,660,690)),('spx',(575,580,585,590,600,615,630,645,660,690))):
        for r1 in rs: print(s,'9:30-%d:%02d'%(r1//60,r1%60),' | '.join('SL%.2f '%fa+f(D1(s,bp=C[s],r0=570,r1=r1,mode=2,sl=2,fa=fa)) for fa in (.1,.15,.2,.3,.5)))
    for r0,r1 in ((1080,1200),(1080,1260),(1080,1320),(1080,1380),(1080,0),(1140,1320),(1200,0),(1080,120),(1080,180)):
        print('xau',r0//60,r1//60,'stop SL đối diện',f(D1('xau',bp=.5,r0=r0,r1=r1,mode=1,sl=0)),'| đóng nến',f(D1('xau',bp=.5,r0=r0,r1=r1,mode=0,sl=0)),'| SL giữa',f(D1('xau',bp=.5,r0=r0,r1=r1,mode=1,sl=1)),'| SL0.3ATR',f(D1('xau',bp=.5,r0=r0,r1=r1,mode=1,sl=2,fa=.3)))

from ctx import *
def get(s,real,tf=15,bp=None,k=1.5,H=60,slip=.5,day=1080):
    d=CR(s,H=H,mode=0,tf=tf,bp=BP.get(s,1) if bp is None else bp,slip=slip).copy();a=np.fromfile(s+'.bin',dtype=DT);h=htf(a,1440,day);j=np.maximum(np.searchsorted(h.t1.values,d.t.values,side='right')-1,0);d['b']=h.brk.values[j]*d.dir
    d['V']=d.vr if real else d.pr;return d
def rule(d,k=1.5,cp=.5): return d[(d.V>=k)&(d.cp>=cp)&(d.pdx==1)&(d.b>=0)]
def show(n,d):
    for c in ('r2','r3','ropp','rt'): 
        q=d[d[c].notna()];print(f'  {n:34s}{c:5s}',f3(q,c),'thắng %.0f%%'%((q[c]>0).mean()*100))
if __name__=='__main__':
    print('KHÓA: CRT H1 (nến 2 quét PDH/PDL, đóng lại trong vùng) + ABS M15 (KL>=1.5TB, đóng nửa ngược cú quét) + D1 không đóng phá ngược')
    show('NAS+SPX nguồn chính',pd.concat([rule(get(s,False)) for s in ('nas','spx')]))
    for n,ss,re in (('NAS Oanda KL thật',('vnas',),1),('SPX Oanda KL thật',('vspx',),1),('Russell Oanda KL thật',('vrut',),1),('NQ+ES tương lai 24-26 KL thật',('vfnq','vfes'),1),('Vàng nguồn chính',('xau',),0),('Vàng Oanda KL thật',('vxau',),1),('USDJPY',('jpy',),0),('DAX CAC FTSE Nikkei',('dax','cac','fts','nik'),0)):
        show(n,pd.concat([rule(get(s,re)) for s in ss]))
    d=pd.concat([rule(get(s,False,bp=0,slip=0)) for s in ('rnas','rn11','rn12','rn13','rn14')]);print('ngẫu nhiên',{c:round(st(d[d[c].notna()],c)[1],3) for c in ('r2','ropp','rt')},len(d))
    print('bỏ từng điều kiện, NAS+SPX, rt và r2')
    for n,f in (('đủ',lambda d:rule(d)),('không cần ABS',lambda d:d[(d.pdx==1)&(d.b>=0)]),('không cần D1',lambda d:d[(d.V>=1.5)&(d.cp>=.5)&(d.pdx==1)]),('không cần PDH/PDL',lambda d:d[(d.V>=1.5)&(d.cp>=.5)&(d.b>=0)]),('KL>=1.2',lambda d:rule(d,1.2)),('KL>=2',lambda d:rule(d,2)),('KL>=2.5',lambda d:rule(d,2.5))):
        d=pd.concat([f(get(s,False)) for s in ('nas','spx')]);print(f'  {n:20s} rt',f3(d),'| r2',f3(d,'r2'))

from ctx import *
def dif(d,m):
    r=''
    for a,b in ((2005,2009),(2010,2018),(2019,2022),(2023,2026)):
        x=d[(d.y>=a)&(d.y<=b)];u=x[m[x.index]].rt;w=x[~m[x.index]].rt
        if len(u)<20: r+='      -        ';continue
        r+=f'{u.mean():+.3f} vs {w.mean():+.3f} (t{(u.mean()-w.mean())/np.sqrt(u.var()/len(u)+w.var()/len(w)):+.1f}) | '
    u=d[m].rt;w=d[~m].rt;return r+f'tất cả t{(u.mean()-w.mean())/np.sqrt(u.var()/len(u)+w.var()/len(w)):+.1f} tỷ lệ {m.mean():.0%}'
D={'Vàng':('xau',False,D1('xau',bp=.5,slip=.5,**A_)),'Vàng Oanda':('vxau',False,D1('vxau',bp=.5,slip=.5,**A_)),'USDJPY':('jpy',False,D1('jpy',bp=.7,slip=.5,**A_)),'EURJPY':('vej',False,D1('vej',bp=1,slip=.5,**A_)),'Bạc':('xag',False,D1('xag',bp=4,slip=.5,**A_)),'NAS nhiễu':('nas',False,N('nas',bp=.5,slip=.5,fa=.3))}
if __name__=='__main__':
    print('== D1 đóng phá NGƯỢC chiều lệnh vs còn lại; đổi giờ cắt ngày')
    for n,(s,re,d) in D.items():
        a,v=bars(s);d=d.sort_values('t').reset_index(drop=True)
        for off in (960,1020,1080,0):
            h=htf(a,1440,off);j=np.maximum(np.searchsorted(h.t1.values,d.t.values,side='right')-1,0);m=pd.Series(h.brk.values[j]*d.dir.values<0);print(f'{n:11s} cắt {off//60:02d}:00',dif(d,m))
    # thay the: vi tri dong cua D1 truoc trong vung, dong cua thay doi
    a,v=bars('xau');d=D['Vàng'][2].sort_values('t').reset_index(drop=True);h=htf(a,1440,1080);j=np.maximum(np.searchsorted(h.t1.values,d.t.values,side='right')-1,1)
    ret=np.sign(h.c.values[j]-h.c.values[j-1])*d.dir.values;print('nến D1 trước ngược màu',dif(d,pd.Series(ret<0)))
    for w in (5,20,50):
        ma=h.c.rolling(w).mean().values[j];print('ngược MA',w,dif(d,pd.Series((h.c.values[j]-ma)*d.dir.values<0)))

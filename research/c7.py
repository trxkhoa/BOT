from ctx import *
from c5 import walk
def lock(s,bp,off=1080,last=945):
    """ngay D1 da dong pha: chi vao cu pha vung A theo chieu D1, doi neu phia nguoc bi pha truoc"""
    a=np.fromfile(s+'.bin',dtype=DT);h=htf(a,1440,off);sp=a['o']*bp/1e4;sx=a['o']*.5/1e4
    d=D1(s,bp=bp,slip=.5,**A_).sort_values('t').reset_index(drop=True);j=np.maximum(np.searchsorted(h.t1.values,d.t.values,side='right')-1,0);b=h.brk.values[j]*d.dir.values
    i0=np.searchsorted(a['t'],d.t.values);res=[]
    for k in np.flatnonzero(b<0):
        dr=d.dir[k];ed=d.entry[k]-(sp[i0[k]] if dr>0 else 0)-dr*sx[i0[k]];R=d.risk[k];other=d.entry[k]-dr*R-(sp[i0[k]] if dr<0 else 0);f=-dr;y=i0[k];ext=ed
        H,L=(ed,other) if dr>0 else (other,ed)
        while y<len(a) and a['sid'][y]==a['sid'][i0[k]] and not(last<=a['mod'][y]<1080):
            if y>i0[k]:
                hit=(a['h'][y]>H) if f>0 else (a['l'][y]<L)
                if hit:
                    lv=max(H,a['o'][y]) if f>0 else min(L,a['o'][y]);ep=lv+(sp[y] if f>0 else 0)+f*sx[y]
                    o=[y]
                    for nm,sl in (('biên',L if f>0 else H+sp[y]),('cực trị',ext if f>0 else ext+sp[y])):
                        r,ye=walk(a['o'],a['h'],a['l'],a['c'],a['mod'],a['sid'],y,f,ep,sl,sp,sx,955);o.append(r)
                    res.append((d.sid[k],a['t'][y],d.y[k],f,o[1],o[2]));break
            ext=max(ext,a['h'][y]) if f<0 else min(ext,a['l'][y]);y+=1
    r=pd.DataFrame(res,columns='sid t y dir rt re'.split());return d,b,r
if __name__=='__main__':
    for s,bp,n in (('xau',.5,'Vàng'),('vxau',.5,'Vàng Oanda'),('xag',4,'Bạc'),('jpy',.7,'USDJPY')):
        d,b,r=lock(s,bp);print(f'{n}: ngày ngược D1 {np.mean(b<0):.0%}; đợi cú phá thuận D1 có {len(r)}/{(b<0).sum()} ngày | SL biên',f3(r),'| SL cực trị',f3(r,'re'))
        k=d[b>=0];print('   chỉ lệnh không ngược D1',f3(k),'| + cú phá thuận',f3(pd.concat([k[['sid','t','y','rt']],r[['sid','t','y','rt']]])))

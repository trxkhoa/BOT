from c1 import *
T=np.dtype([("t","<i8"),("o","<f8"),("h","<f8"),("l","<f8"),("c","<f8"),("sid","<i4"),("mod","<i2"),("dow","<i2")])
import ctx,glob
for s in ('xau','vxau'):
    for tf,sw in ((15,2),(15,3),(10,3),(15,5)):
        d=add(base(s,tf,sw),s);c=ctx.ctx(s);d=d[(d['mode']==0)&(d.radr>=.05)&(d['mod']<900)]
        i=np.searchsorted(c['t'],d.t.values);k=c['k'][i];dr=d.dir.values
        # dinh/day truoc gio A (18-20h) va sau nua dem
        a=np.fromfile(f'../ict/{s}.bin',dtype=T);r=c['r'];kk=c['k'];n=len(kk);D=kk.max()+1
        eh=np.full(D,-np.inf);el=np.full(D,np.inf);m=r<120;np.maximum.at(eh,kk[m],a['h'][m]);np.minimum.at(el,kk[m],a['l'][m])
        h=np.where(r>=360,a['h'],-np.inf);l=np.where(r>=360,a['l'],np.inf);S=pd.Series(h).groupby(kk).cummax().values;L_=pd.Series(l).groupby(kk).cummin().values;i1=np.maximum(i-1,0)
        up=S[i1]>c['ah'][k];dn=L_[i1]<c['al'][k];same=k==kk[i1];up&=same;dn&=same
        brk=np.where(dr>0,up&~dn,dn&~up);eU=eh[k]>c['ah'][k];eD=el[k]<c['al'][k];eF=np.where(dr>0,eU,eD);eA=np.where(dr>0,eD,eU);none=~up&~dn
        print('##',s,tf,sw)
        for n_,q in {'dinh nghia cu (ab)':d['ab'].values==1,'pha sau 0h, chua pha phia kia':brk,'  + phia nguoc 18-20h da vuot':brk&eA,'  + phia nguoc 18-20h chua vuot':brk&~eA,'  + cung phia 18-20h da vuot':brk&eF&~eA,'  + khong phia nao':brk&~eF&~eA,'chua pha gi sau 0h, 18-20h vuot cung phia':none&eF&~eA,'chua pha gi, khac':none&~(eF&~eA)}.items():
            f=first(d[q]);print(f'  {n_:44s}',l4(f,'b3'),'EOD',l4(f,'rE')[:22])
    ctx._C.clear();[os.remove(x) for x in glob.glob('/tmp/s_*')]

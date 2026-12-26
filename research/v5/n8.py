from m1 import *
from n3 import L
def by(s,d,bp):
    r,_=ap(s,d,bp,be=1.5,off=.05);d=d.copy();d['rt']=r;return d
print('== USDJPY lần vào lại (BE 1,5R)')
for s,bp in (('jpy',.7),):
    d=D1(s,bp=bp,slip=.5,**A_,max=2).sort_values('t').reset_index(drop=True);d['x']=d.rt;e=by(s,d,bp)
    for k in (1,2): print('lần',k,L(e[e.nth==k]))
    f=e[e.nth==2];
    for h0,h1 in ((0,180),(180,360),(360,570),(570,960)): 
        z=f[(f['mod']>=h0)&(f['mod']<h1)]; print('  lần 2 vào giờ',h0//60,h1//60,L(z) if len(z)>60 else len(z))
print('== NAS nhiễu lần 2');d=N('nas',bp=.5,slip=.5,fa=.3,max=3).sort_values('t').reset_index(drop=True)
for k in (1,2,3): print(k,L(d[d.nth==k]))
print('== ICT 10h: M2, M3 và gộp')
for s,bp in (('nas',.5),('spx',.7),('xau',.5),('jpy',.7)):
    a=flt(cand(s,2,bp));b=flt(cand(s,3,bp));print(s,'M2',L(a,'r2'));print(s,'M3',L(b,'r2'));u=a[~a.sid.isin(b.sid)];print(s,'M2 khi M3 không có lệnh',L(u,'r2'));w=b[~b.sid.isin(a.sid)];print(s,'M3 khi M2 không có',L(w,'r2'));z=b[b.sid.isin(a.sid)];print(s,'M3 khi M2 cũng có',L(z,'r2'));g=pd.concat([b,u]);print(s,'GỘP',L(g,'r2'))

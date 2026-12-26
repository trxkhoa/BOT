from c8 import *
def y(n,d,c='rt'):
    g=d.groupby('y')[c].agg(['size','mean','sum']);print(n,'n',len(d),'TB %+.3f t%+.1f'%st(d,c)[1:],{int(k):(int(r['size']),round(r['sum'],1)) for k,r in g.iterrows()})
for s,re in (('nas',0),('spx',0),('vnas',1),('vspx',1),('vfnq',1),('vfes',1)): y(s,rule(get(s,re)))
# cung giai doan 8/2024-10/2026: proxy vs KL that, cung du lieu futures
for s,m in (('vfnq','nas'),('vfes','spx')):
    a=rule(get(s,True));b=rule(get(s,False));c=rule(get(m,False));t0=a.t.min();c=c[c.t>=t0]
    print(s,'KL thật %d %+.3f | proxy cùng nguồn %d %+.3f | nguồn chính proxy %d %+.3f'%(len(a),a.rt.mean(),len(b),b.rt.mean(),len(c),c.rt.mean()),'trùng KL/proxy',len(set(a.t)&set(b.t)),'trùng chính',len(set(a.t)&set(c.t)))
a=rule(get('vnas',True));b=rule(get('vnas',False));print('Oanda NAS KL thật %d %+.3f, proxy %d %+.3f, trùng %d'%(len(a),a.rt.mean(),len(b),b.rt.mean(),len(set(a.t)&set(b.t))))
# gio vao
d=pd.concat([rule(get('nas',False)),rule(get('vnas',True))]);d['g']=pd.cut(d['mod'],[-1,119,299,509,569,719,960,1440]);print(d.groupby(['sym','g'],observed=True).rt.agg(['size','mean']).round(3).unstack(0))
print('SL %',(rule(get('nas',False)).risk/rule(get('nas',False)).entry*100).describe().round(3).to_dict())
for q in (0,.1,.15,.2): 
    for s,re in (('nas',0),('vnas',1),('vfnq',1)): 
        d=rule(get(s,re));d=d[d.risk/d.entry*100>=q];print('SL>=%.2f%%'%q,s,f3(d))
for bp in (0,.5,1,2): 
    d=rule(get('nas',False,bp=bp));print('phí',bp,f3(d))
print('--- lân cận NAS (chính | Oanda KL thật)')
for lab,kw,rk in (('gốc',{},{}),('nến M5',dict(tf=5),{}),('nến M30',dict(tf=30),{}),('cắt ngày 17h',dict(day=1020),{}),('KL 1.3',{},dict(k=1.3)),('KL 1.8',{},dict(k=1.8)),('đóng 0.6',{},dict(cp=.6)),('đóng 0.4',{},dict(cp=.4)),('CRT H2',dict(H=120),{}),('CRT H4',dict(H=240),{}),('CRT M30',dict(H=30),{})):
    print(f'{lab:12s}',f3(rule(get('nas',False,**kw),**rk)),'||',f3(rule(get('vnas',True,**kw),**rk)))

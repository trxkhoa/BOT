from ctx import *
for s in ('xau','nas','spx','eu'):
    for tf,sw in ((5,3),(15,3)):
        d=add(base(s,tf,sw),s);d=d[d['mod']<930]
        for md,mn in ((0,'BOS vao ngay'),(1,'OB'),(3,'FVG'),(5,'OB+CHoCH LTF'),(6,'quet')):
            q=d[d['mode']==md]
            print('##',s,tf,mn,l4(q,'r2'))
            for k in ('ab','xa','xp','xo','xd','xm','x9','xc'):
                for v in (1,-1):
                    z=q[q[k]==v]
                    if len(z)>200: print(f'   {k}={v:+d}',l4(z,'r2'),'EOD',l4(z,'rE'))

from m1 import *
B=book()
print('== ICT 10h đo lại (thoát gốc = TP 2R hoặc 15:55)')
for n in ('NAS ICT','SPX ICT'):
    s,d,bp=B[n];d=d.copy();d['x']=d.rt;y=d.y.values;r0,_=ap(s,d,bp,tp=2.);print('\n##',n,'khớp r2 của engine: lệch TB %.4f'%(r0-d.r2.values).mean())
    print('TP2 (gốc)      ',line(r0,y))
    for lab,p in [(f'TP2 BE{b}',dict(tp=2.,be=b)) for b in (.5,.75,1.,1.5)]+[(f'TP2 BE{b}+.05',dict(tp=2.,be=b,off=.05)) for b in (1.,1.5)]+[('TP3',dict(tp=3.)),('TP3 BE1.5',dict(tp=3.,be=1.5)),('TP5',dict(tp=5.)),('không TP',{}),('không TP BE1.5',dict(be=1.5)),('không TP BE2',dict(be=2.)),('trail 1/1',dict(trail_b=1.,trail_k=1.)),('trail 2/1.5',dict(trail_b=2.,trail_k=1.5))]:
        r,w=ap(s,d,bp,**p);print(f'{lab:15s}',line(r,y),'dừng %.0f%%'%(100*(w==1).mean()))
print('\n== NAS nhiễu: nguồn khác')
for s,bp in (('vnas',.5),('vspx',.7),('spx',.7),('vfnq',.5),('rnas',0)):
    d=N(s,bp=bp,slip=.5 if s!='rnas' else 0,fa=.3).sort_values('t').reset_index(drop=True);d['x']=d.rt;y=d.y.values;print('\n##',s,len(d));sl=.5 if s!='rnas' else 0
    for lab,p in (('gốc',{}),('BE .5',dict(be=.5)),('BE 1',dict(be=1.)),('BE 1.5',dict(be=1.5)),('trail 1/1',dict(trail_b=1.,trail_k=1.)),('trail 1.5/1',dict(trail_b=1.5,trail_k=1.)),('TP 1.5',dict(tp=1.5))):
        r,w=ap(s,d,bp,slip=sl,**p);print(f'{lab:12s}',line(r,y))
print('\n== NAS nhiễu: SL khác nhau, cộng BE/trail (nguồn chính | Oanda)')
for fa in (.15,.2,.25,.3,.4):
    for s in ('nas','vnas'):
        d=N(s,bp=.5,slip=.5,fa=fa).sort_values('t').reset_index(drop=True);d['x']=d.rt;y=d.y.values
        for lab,p in (('gốc',{}),('BE1.5',dict(be=1.5)),('trail1/1',dict(trail_b=1.,trail_k=1.))): print(f'fa={fa} {s:5s} {lab:9s}',line(ap(s,d,.5,**p)[0],y))

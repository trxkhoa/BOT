from oos import *
import numpy as np,pandas as pd,sys
W={'Á 20-22':(1200,1320),'nửa đêm 0-1':(1440,1500),'London 2-5':(120,300),'London 3-4':(180,240),'NY 8:30-9:30':(510,570),'9:30-10':(570,600),'macro 9:50-10:10':(590,610),'10-11 (đang dùng)':(600,660),'macro 10:50-11:10':(650,670),'11-12':(660,720),'PM 13:30-14':(810,840),'PM 14-15':(840,900),'macro 13:50-14:10':(830,850),'macro 14:50-15:10':(890,910),'MOC 15:15-15:45':(915,945)}
C={'nas':.5,'spx':.7,'xau':.5,'jpy':.7}
def P_(d,a,b): x=d[(d.y>=a)&(d.y<=b)].r2;return x.mean() if len(x)>=25 else np.nan
rows=[]
for s in C:
    for w,(a,b) in W.items():
        if a>=1200: continue
        for tf in (1,2,3,5):
            try: d=add(one(s,dict(ws=a,we=b,cancel=min(b+30,945),tf=tf,ent=2,sl=2,bp=C[s],mask=3)))
            except Exception as e: continue
            if len(d)<50: continue
            for lab,f in (('không lọc',d),('lọc như 10h',d[(d.mido>0)&d.prem.astype(bool)]),('lọc + T2-T4',d[(d.mido>0)&d.prem.astype(bool)&(d.dow<=2)])):
                if len(f)<80: continue
                rows.append((s,w,tf,lab,len(f),f.r2.mean(),f.r2.mean()/f.r2.std()*len(f)**.5,P_(f,2010,2018),P_(f,2019,2022),P_(f,2023,2026)))
G=pd.DataFrame(rows,columns='s w tf loc n avg t a b c'.split());G.to_pickle('n2.pkl');print(len(G),'dương 2010-18: %.0f%%'%(100*(G.a>0).mean()))
pd.set_option('display.width',220);print(G[(G.a>0)&(G.b>0)&(G.c>0)].sort_values('t',ascending=False).head(40).round(3).to_string())
sel=G[(G.a>.05)];sel=sel[sel.a*np.sqrt(sel.n*.53)/1.35>=1.5];print('chọn bằng 2010-18 (t>=1,5):',len(sel),'trung bình trong mẫu %.3f'%sel.a.mean(),'sau đó 19-22 %.3f'%sel.b.mean(),'23-26 %.3f'%sel.c.mean());print(sel[sel.w!='10-11 (đang dùng)'].sort_values('a',ascending=False).round(3).to_string())

import pandas as pd,numpy as np
pd.set_option('display.width',250);pd.set_option('display.max_rows',500)
G=pd.read_pickle('s1b.pkl')
for s in ('nas','xau','spx','eu'):
    g=G[(G.s==s)&(G.n1>=100)&(G.m2>0)&(G.m3>0)&(G.m1>0)].sort_values('T',ascending=False)
    print('##',s,len(g),'duong ca 3 giai doan /',((G.s==s)&(G.n1>=100)).sum());print(g.head(40)[['tf','sw','mode','f','w','ex','n1','m1','n2','m2','n3','m3','T']].round(3).to_string())
for s in ('nas','xau','spx','eu','rnas','rxau','neu1'):
    g=G[(G.s==s)&(G.n1>=100)];print(s,'ti le duong ca 3:',round(((g.m1>.03)&(g.m2>.03)&(g.m3>.03)).mean()*100,2),'%')

import pandas as pd,numpy as np
pd.set_option('display.width',250);pd.set_option('display.max_rows',500)
G=pd.read_pickle('s2b.pkl');G=G[G.n1>=120]
def reg(s,cs,k=25):
    g=G[(G.s==s)&G.c.isin(cs)]
    p=g.groupby(['c','tf','mode','w','ex']).agg(n=('M','size'),N=('N','median'),m1=('m1','mean'),m2=('m2','mean'),m3=('m3','mean'),T=('T','mean'),mn=('M','min')).reset_index();p=p[p.n>=8]
    p['w3']=p[['m1','m2','m3']].min(axis=1);print('##',s);print(p[p.w3>-.02].sort_values('T',ascending=False).head(k).round(3).to_string())
reg('xau',['ab','xa+','xd+','-','xm+','xc+','xc-']);reg('rxau',['ab','xa+','xd+','-','xm+','xc+','xc-'],12);reg('nas',list(G.c.unique()),30);reg('rnas',list(G.c.unique()),12);reg('spx',list(G.c.unique()),30);reg('eu',list(G.c.unique()),20);reg('neu1',list(G.c.unique()),8)

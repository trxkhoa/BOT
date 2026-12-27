from c1 import *
def go(s,tf,sw,md,cond,win,**k):
    d=add(base(s,tf,sw),s);m=d['mod'].values;a,b=win;w=((m>=a)&(m<b)) if a<b else ((m>=a)|(m<b))
    d=d[w&(d['mode']==md)]
    for q,v in cond.items(): d=d[d[q]==v]
    return first(d)

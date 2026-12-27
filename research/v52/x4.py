from X import *
for s in ('xau','vxau','xag','eu','nas','spx','uj','gu','rxau'): d=X(s,2);print('S2',s,ln(d))
for s in ('xau','vxau'):
    for tf,sw in ((5,3),(10,2),(10,3),(10,4),(12,3),(15,2),(15,3),(15,4),(15,5),(20,3),(30,3)): print(s,'S2',tf,sw,ln(X(s,2,tf,sw)))
    for bp,sl in ((.5,.5),(1.,.5),(1.,1.),(1.5,1.5)): print(s,'S2 phi',bp,sl,ln(X(s,2,bp=bp,slip=sl)))
    for be in (0,1,1.5,2,3,4): print(s,'BE',be,'S2',ln(X(s,2,be=be)),'| S3',ln(X(s,3,be=be)))

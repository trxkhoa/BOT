from X import *
for st_,S in ((1,('nas','vnas','spx','vspx','vrut','dax','fts','eu','xau','rnas','rn11','rn12','rn13','rn14')),(2,('xau','vxau','xag','eu','nas','spx','uj','rxau')),(3,('xau','vxau','xag','eu','nas','spx','uj','rxau'))):
    for s in S:
        d=X(s,st_);print('S%d'%st_,s,ln(d));
        if s in('nas','vnas','spx','vspx','xau','vxau'): print('      mua',ln(d[d.dir>0]));print('      ban',ln(d[d.dir<0]))

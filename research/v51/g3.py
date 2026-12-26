from f2 import *
pd.options.display.width=250
for s in ('uj','ej','gj','aj'):
    a=load(s);b=load(s+'E')
    for nm,o in (('giờ NY',a),('giờ Tokyo (UTC-5 cố định)',b)):
        q=o.xs(1,level='mode').xs(0,level='sl').xs(955,level='flat').xs('rt',level='ex');q=q[q.index.get_level_values(0).isin([1080,1140,1200,1260,1320,0,60])];print('\n##',s,nm);print(q[['N','M','T','m0','m1','m2','m3']].round(3).to_string())

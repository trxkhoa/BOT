from ctx import *
def first(d,k=1):
    d=d.sort_values('t',kind='stable');return d[d.groupby('sid').cumcount()<k]
if __name__=='__main__':
    for s in ('nas','vnas','spx','vspx','vrut','xau','vxau','eu','rnas','rn11'):
        for tf in (3,5,15):
            for sw in (2,3,5):
                d=add(base(s,tf,sw),s);d=d[(d.xd==-1)&((d['mod']<925)|(d['mod']>=1080))]
                o=[]
                for md in (0,3,8,1): o.append(f'm{md}: '+l4(first(d[d['mode']==md]),'rE'))
                print(s,tf,sw,' || '.join(o))

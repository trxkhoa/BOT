from kelport211 import *
L=K[:7]+K[9:12];st=pd.date_range('2011-01-01','2025-10-01',freq='MS');O={}
for nm,fn in (('Cố định 0,25%',lambda s,e:run('fix',.25,10000,s,e,models=L)),('Cố định 0,5%',lambda s,e:run('fix',.5,10000,s,e,models=L)),('Cố định 1%',lambda s,e:run('fix',1.,10000,s,e,models=L)),('Kelly (mặc định, InpKellyFrac = 1)',lambda s,e:run2(1.,10000,s,e,grow=False,models=L)),('Kelly, InpKellyFrac = 1,5',lambda s,e:run2(1.5,10000,s,e,grow=False,models=L))):
    x=[fn(s,s+pd.DateOffset(years=1)) for s in st];ret=np.array([z['ret'] for z in x]);d=np.array([z['dd'] for z in x]);lo=np.array([z['low'] for z in x]);O[nm]=dict(med=float(np.median(ret)),p5=float(np.percentile(ret,5)),dd95=float(np.percentile(d,95)),hit=float((lo<=-.08+1e-9).mean()),neg=float((ret<0).mean()),n=float(np.mean([z['n'] for z in x])),rk=float(np.mean([z['rk'] for z in x])));print(nm,{k:round(v,3) for k,v in O[nm].items()},len(st))
pickle.dump(O,open('kf11.pkl','wb'))

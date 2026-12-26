import numpy as np,pandas as pd,glob
DT=[('t','<i8'),('o','<f8'),('h','<f8'),('l','<f8'),('c','<f8'),('sid','<i4'),('mod','<i2'),('dow','<i2')]
def save(d,s):
    d=d.dropna(subset=['open','high','low','close']).drop_duplicates('t').sort_values('t').reset_index(drop=True);ny=d.t.dt.tz_convert('America/New_York').dt.tz_localize(None);ep=(d.t.dt.tz_localize(None)-pd.Timestamp(0)).dt.total_seconds().values.astype('int64');sd=ny+pd.Timedelta(hours=6)
    a=np.zeros(len(d),dtype=DT);a['t']=ep
    for q,w in (('o','open'),('h','high'),('l','low'),('c','close')): a[q]=d[w]
    a['h']=np.maximum.reduce([a['h'],a['o'],a['c']]);a['l']=np.minimum.reduce([a['l'],a['o'],a['c']])
    a['sid']=(sd.dt.normalize()-pd.Timestamp(0)).dt.days;a['mod']=ny.dt.hour*60+ny.dt.minute;a['dow']=sd.dt.dayofweek;a.tofile(s+'.bin')
    d.volume.fillna(0).astype('float32').values.tofile(s+'.v');print(s,len(a),ny.iloc[0],ny.iloc[-1],'KL trung vi',d.volume.median(),'thieu',float((d.volume.fillna(0)<=0).mean()))
O='/tmp/fsx/r/pyfinancialdata/data/currencies/oanda/';I='/home/claude/data/idx/financial-data/pyfinancialdata/data/currencies/oanda/'
for p,s in ((O+'XAU_USD','vxau'),(I+'NAS100_USD','vnas'),(I+'SPX500_USD','vspx'),(I+'US2000_USD','vrut'),(O+'EUR_JPY','vej')):
    d=pd.concat([pd.read_csv(f) for f in glob.glob(p+'/*/*.csv')]);d['t']=pd.to_datetime(d.time,utc=True);save(d,s)
for s,g in (('vfnq','NQ'),('vfes','ES')):
    d=pd.concat([pd.read_csv(f,usecols=['datetime','open','high','low','close','volume']) for f in glob.glob(f'/home/claude/data/idx/BARS/{g}/1min/*stitched.csv')]);d['t']=pd.to_datetime(d.datetime,utc=True);d=d[d.volume.notna()];save(d,s)
a=pd.read_csv('/home/claude/data/xauusd-market-data/data/xauusd_5m_100k.csv');b=pd.read_csv('/home/claude/data/xauusd-market-data/data/xauusd_5m.csv');d=pd.concat([a,b]).rename(columns={'vol':'volume'});d['t']=pd.to_datetime(d.datetime_utc,utc=True,format='mixed').dt.floor('5min');save(d,'v5xau')
d=pd.read_csv('/home/claude/data/xauusd-market-data/data/xauusd_1m.csv').rename(columns={'vol':'volume'});d['t']=pd.to_datetime(d.datetime_utc,utc=True);save(d,'v1xau')

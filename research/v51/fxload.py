import pandas as pd,numpy as np,glob,os
S='/home/claude/data/fxsrc/';O='/home/claude/data/ict/'
T=[('t','<i8'),('o','<f8'),('h','<f8'),('l','<f8'),('c','<f8'),('sid','<i4'),('mod','<i2'),('dow','<i2')]
def save(d,s,k=None,note=''):
    d=d.dropna().drop_duplicates('t').sort_values('t').reset_index(drop=True);ny=d.t.dt.tz_convert('America/New_York').dt.tz_localize(None);sd=ny+pd.Timedelta(hours=6)
    k=k or 1000/d.close.median();a=np.zeros(len(d),dtype=T);a['t']=(d.t.dt.tz_localize(None)-pd.Timestamp(0)).dt.total_seconds().values.astype('int64')
    for q,w in (('o','open'),('h','high'),('l','low'),('c','close')): a[q]=d[w]*k
    a['h']=np.maximum.reduce([a['h'],a['o'],a['c']]);a['l']=np.minimum.reduce([a['l'],a['o'],a['c']])
    a['sid']=(sd.dt.normalize()-pd.Timestamp(0)).dt.days;a['mod']=ny.dt.hour*60+ny.dt.minute;a['dow']=sd.dt.dayofweek;a.tofile(O+s+'.bin')
    m=pd.Series(np.log(a['h']/a['l'])).groupby([ny.dt.year,a['mod']]).mean().unstack();w=m.loc[:,120:660].fillna(0).idxmax(axis=1);j=np.abs(np.diff(np.log(a['c'])))
    print(s,note,len(a),ny.iloc[0],ny.iloc[-1],'k%.6g'%k,'nhảy>3%%: %d'%(j>.03).sum(),'phút mạnh nhất:',{int(y)%100:f'{int(v)//60}:{int(v)%60:02d}' for y,v in w.items()},'nghìn nến:',{int(y)%100:int(v//1000) for y,v in ny.dt.year.value_counts().sort_index().items()},flush=True)
def axi(p):
    d=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f'{S}lx/data/cache/{p}_M1/*.parquet'))]);return d
def gd(p,k='forex'):
    f=glob.glob(f'{S}gd_{p}/*_1m.csv')[0];d=pd.read_csv(f);d['t']=pd.to_datetime(d.datetime,utc=True);return d[['t','open','high','low','close']]
def duk(p):
    L=[]
    for f in sorted(glob.glob(f'{S}x/{p}/**/*_M_BID_*.csv',recursive=True)):
        if '__MACOSX' in f: continue
        d=pd.read_csv(f);L.append(d)
    return pd.concat(L)

from fxbuild import *
def lagtab():
    x=ax('EURUSD');ref=join(cut(oan('EUR_USD'),'2005','2010-01-03 22:00'),H('EURUSD')).set_index('t').close;ref=ref[~ref.index.duplicated()].sort_index()
    s=x.set_index('t').close;s=s[~s.index.duplicated()].sort_index();s=np.log(s[::1]).resample('5min').last().ffill().diff();r=np.log(ref).resample('5min').last().ffill().diff();o={}
    wk=s.index.tz_localize(None).to_period('W-SAT')
    D=pd.DataFrame({'w':wk,'s':s.values},index=s.index)
    for h in (-3,-2,-1,0,1,2,3): D[h]=r.shift(freq=pd.Timedelta(hours=-h)).reindex(s.index).values   # nến axi tại t khớp ref tại t+h
    C=D.groupby('w').apply(lambda g:g[[-3,-2,-1,0,1,2,3]].corrwith(g.s));L=C.idxmax(axis=1);L[C.max(axis=1)<.5]=np.nan;L=L.ffill().bfill();print(L.groupby(L.index.year).value_counts().unstack().fillna(0).astype(int).to_string());print('tương quan nhỏ nhất',C.max(axis=1).min(),(C.max(axis=1)<.8).sum());L.to_pickle('axilag.pkl');return L
if __name__=='__main__':
    L=lagtab();ch=L[L!=L.shift()];print(ch.to_string()[:1500])

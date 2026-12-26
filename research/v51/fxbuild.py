from fxload import *
import sys;sys.path.insert(0,'/home/claude/data/sim');import idxdata,gc
H=lambda n:idxdata.load(n)[['t','open','high','low','close']]
U=lambda x:pd.Timestamp(x,tz='UTC')
def oan(n):
    d=pd.concat([pd.read_csv(f) for f in glob.glob(f'/home/claude/data/idx/financial-data/pyfinancialdata/data/currencies/oanda/{n}/*/*.csv')]);d['t']=pd.to_datetime(d.time,utc=True);return d[['t','open','high','low','close']]
def lag():
    L=pd.read_pickle('axilag.pkl').astype(int);k=L.index.start_time
    L[(k>='2011-08-28')&(k<'2011-09-11')]=1;L[(k>='2013-06-02')&(k<'2013-06-16')]=1;L[(k>='2024-08-18')&(k<'2024-08-25')]=0;return L
def ax(p):
    d=axi(p);t=pd.to_datetime(d.time_utc);d['t']=(t+pd.to_timedelta(lag().reindex(t.dt.to_period('W-SAT')).values,unit='h')).dt.tz_localize('UTC').astype('datetime64[ns, UTC]');
    return d[['t','open','high','low','close','spread']]
def mul(a,b,op):
    m=a.merge(b,on='t',suffixes=('','_b'));z=pd.DataFrame({'t':m.t})
    if op=='*':
        z['open']=m.open*m.open_b;z['close']=m.close*m.close_b;hi=m.high*m.high_b;lo=m.low*m.low_b
    else: z['open']=m.open/m.open_b;z['close']=m.close/m.close_b;hi=m.high/m.low_b;lo=m.low/m.high_b
    top=z[['open','close']].max(axis=1);bot=z[['open','close']].min(axis=1);z['high']=top+(hi-top)*.5;z['low']=bot-(bot-lo)*.5;return z   # đỉnh/đáy thật nằm giữa hai giới hạn
def dk(p):
    d=duk(p);d=d.rename(columns={'Open':'open','High':'high','Low':'low','Close':'close'});s=d['Local time'];off=s.str[-5:].astype(int)//100
    d['t']=(pd.to_datetime(s.str[:19],format='%d.%m.%Y %H:%M:%S')-pd.to_timedelta(off,unit='h')).dt.tz_localize('UTC');return d[(d.high>d.low)|(d.Volume>0)][['t','open','high','low','close']]
def join(*L): return pd.concat(L)
cut=lambda d,a,b:d[(d.t>=U(a))&(d.t<U(b))][['t','open','high','low','close']]
if __name__=='__main__':
    eu,gu,au,uj=H('EURUSD'),H('GBPUSD'),H('AUDUSD'),H('USDJPY')
    sp={}
    a=ax('GBPJPY');sp['GBPJPY']=a.assign(y=a.t.dt.year,b=a.spread/1000/a.close*1e4,h=a.t.dt.tz_convert('America/New_York').dt.hour).groupby(['y','h']).b.median().unstack().loc[2015:];s=mul(gu,uj,'*');j=a.merge(s,on='t');print('GBPJPY thật so với ghép: lệch đóng (phần vạn)',((j.close_x/j.close_y-1).abs()*1e4).describe(percentiles=[.5,.95]).round(2).to_dict(),'đỉnh lệch TB',((j.high_x/j.high_y-1)*1e4).mean().round(3),'đáy',((j.low_x/j.low_y-1)*1e4).mean().round(3));save(join(cut(a,'2006','2026-01-01'),cut(s,'2026-01-01','2027')),'gj')
    e=ax('EURJPY');sp['EURJPY']=e.assign(y=e.t.dt.year,b=e.spread/1000/e.close*1e4,h=e.t.dt.tz_convert('America/New_York').dt.hour).groupby(['y','h']).b.median().unstack().loc[2015:];s=mul(eu,uj,'*');save(join(cut(e,'2006','2026-01-01'),cut(s,'2026-01-01','2027')),'ej')
    c=ax('CHFJPY');sp['CHFJPY']=c.assign(y=c.t.dt.year,b=c.spread/1000/c.close*1e4,h=c.t.dt.tz_convert('America/New_York').dt.hour).groupby(['y','h']).b.median().unstack().loc[2015:];save(c[['t','open','high','low','close']],'cj')
    x=ax('EURUSD');sp['EURUSD']=x.assign(y=x.t.dt.year,b=x.spread/1e5/x.close*1e4,h=x.t.dt.tz_convert('America/New_York').dt.hour).groupby(['y','h']).b.median().unstack().loc[2015:]
    pd.to_pickle(sp,'fxspread.pkl')
    save(join(cut(mul(e,x,'/'),'2007','2010-01-03 22:00'),uj),'uj')
    ou=oan('EUR_USD');save(join(cut(ou,'2005','2010-01-03 22:00'),eu),'eu');og=oan('GBP_USD');save(join(cut(og,'2005','2010-01-03 22:00'),gu),'gu');oa=oan('AUD_USD');save(join(cut(oa,'2005','2010-01-03 22:00'),au),'au')
    oj=oan('AUD_JPY');save(join(cut(oj,'2005','2020-05-14'),cut(mul(au,uj,'*'),'2020-05-14','2027')),'aj')
    save(mul(eu,gu,'/'),'eg')
    ch=dk('chf');save(join(cut(ch,'2007','2023-04-01'),cut(mul(uj,c,'/'),'2023-04-01','2026-01-01'),cut(gd('usdchf'),'2026-03-27','2027')),'uc')
    cd=oan('USD_CAD');d5=dk('cad');save(join(cut(cd,'2005','2020-05-14')),'uca');save(cut(d5,'2020-05-14','2023-04-01'),'uc5');save(gd('usdcad'),'ucg')
    del x,e,c,a;gc.collect()

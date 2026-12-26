from fxbuild import *
def rb(s,k):
    a=np.fromfile(O+s+'.bin',dtype=T);return pd.DataFrame({'t':pd.to_datetime(a['t'],unit='s').tz_localize('UTC').astype('datetime64[ns, UTC]'),'open':a['o']/k,'high':a['h']/k,'low':a['l']/k,'close':a['c']/k})
w=sys.argv[1]
if w=='aj': save(join(cut(oan('AUD_JPY'),'2005','2020-05-14'),cut(mul(cut(rb('au',1322),'2020-05-14','2027'),cut(rb('uj',9.11),'2020-05-14','2027'),'*'),'2020-05-14','2027')),'aj')
if w=='eg': save(mul(rb('eu',1),rb('gu',1),'/'),'eg')
if w=='uc': save(join(cut(dk('chf'),'2007','2023-04-01'),cut(mul(cut(rb('uj',9.11),'2023-04-01','2026-01-01'),cut(rb('cj',8.876),'2023-04-01','2026-01-01'),'/'),'2023-04-01','2026-01-01'),cut(gd('usdchf'),'2026-03-27','2027')),'uc')
if w=='ca':
    save(cut(oan('USD_CAD'),'2005','2020-05-14'),'uca');save(gd('usdcad'),'ucg')
    e=pd.read_csv(S+'ejt/USDCAD/USDCADm15.csv');print(e.tail(2).to_string())

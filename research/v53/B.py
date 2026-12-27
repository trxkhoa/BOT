from A import *
pd.set_option('display.width',260);pd.set_option('display.max_columns',40)
def T_(nm): return pd.read_pickle(f'/home/claude/data/tp/t_{nm.replace(" ","_").replace(":","")}.pkl')
for nm in (sys.argv[1:] or BASE):
    T=T_(nm);b=BASE[nm];print('\n=====',nm)
    o=[]
    for (s,e),g in T.groupby(['SL','BE'],sort=False):
        n=g[g.TP=='Không TP'].iloc[0];q=g[g.TP!='Không TP'];top=q.nlargest(8,'t');o.append((s,e,n.avg,n.t,q.t.max(),top.t.mean(),top.t10.mean(),top.t19.mean(),top.t23.mean(),top.a10.mean(),top.a19.mean(),top.a23.mean()))
    o=pd.DataFrame(o,columns=['SL','BE','noTP_avg','noTP_t','maxt','top8t','t10','t19','t23','a10','a19','a23'])
    p=o.pivot(index='SL',columns='BE',values='top8t');p=p.loc[list(dict.fromkeys(T.SL)),list(BE)];print(p.round(2).to_string())
    # đường cong theo TP với SL, BE hiện tại
    q=T[(T.SL==b[0])&(T.BE==b[1])];print(q[~q.TP.str.contains('^\\d|Thanh')][['TP','avg','t','t10','t19','t23','win','hit']].round(3).to_string(index=False))

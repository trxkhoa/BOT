from M import *
def G(nm): return pickle.load(open(f'/home/claude/data/tp/g_{nm.replace(" ","_").replace(":","")}.pkl','rb'))
BASE={'Vàng phá vùng Á':('1 vùng','Về entry 1,5R','Không TP'),'USDJPY phá vùng Á':('1 vùng','Về entry 1,5R','Không TP'),'NAS100 vùng nhiễu':('0.3 ADR','Chạy theo 1R','Không TP'),'NAS100 trước giờ mở cửa':('1 vùng','Về entry 1,5R','Không TP'),'NAS100 ICT 10h':('1 gốc','Về entry 1,5R','2R'),'SP500 ICT 10h':('1 gốc','Về entry 1,5R','2R'),'USDJPY giờ chốt: mua':('0.3 ADR','Về entry 1,5R','Không TP'),'USDJPY giờ chốt: bán':('0.2 ADR','Về entry 1,5R','Không TP'),'Vàng SMC2':('1 gốc','Về entry 3R','Không TP'),'Vàng SMC3':('1 gốc','Về entry 3R','Không TP'),'NAS100 SMC1':('1 gốc','Về entry 3R','Không TP'),'SP500 SMC1 mua':('1 gốc','Về entry 3R','Không TP')}
PER=((2005,2009),(2010,2018),(2019,2022),(2023,2026))
def tab(nm):
    g=G(nm);d,r,h=g['d'],g['r'],g['h'];y=d.y.values;R=[]
    for a in range(r.shape[1]):
        for b in range(r.shape[2]):
            for t in range(r.shape[3]):
                x=r[:,a,b,t];q=[x[(y>=u)&(y<=v)] for u,v in PER];R.append((g['S'][a],g['B'][b],g['T'][t],len(x),x.mean(),tst(x),*[z.mean() if len(z)>10 else np.nan for z in q],*[tst(z) if len(z)>10 else np.nan for z in q],(x>.05).mean(),(h[:,a,b,t]==3).mean()))
    return pd.DataFrame(R,columns=['SL','BE','TP','n','avg','t','a05','a10','a19','a23','t05','t10','t19','t23','win','hit'])
if __name__=='__main__':
    pd.set_option('display.width',250);pd.set_option('display.max_rows',500)
    for nm in (sys.argv[1:] or BASE):
        T=tab(nm);T.to_pickle(f'/home/claude/data/tp/t_{nm.replace(" ","_").replace(":","")}.pkl');b=BASE[nm]
        print('\n=====',nm);k=T[(T.SL==b[0])&(T.BE==b[1])&(T.TP==b[2])];print('HIỆN TẠI',k.round(3).to_string(index=False,header=True))
        q=T[(T.SL==b[0])&(T.BE==b[1])].sort_values('t',ascending=False);print('-- giữ SL và cách dời hiện tại, đổi TP');print(q.head(14).round(3).to_string(index=False))
        print('-- tốt nhất theo t 2010-18');print(T[T.TP!='Không TP'].sort_values('t10',ascending=False).head(8).round(3).to_string(index=False));print('-- tốt nhất theo t cả kỳ');print(T.sort_values('t',ascending=False).head(6).round(3).to_string(index=False))

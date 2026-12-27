from c1 import *
import ctx,glob
T8=pd.read_pickle('../ea2/tr8.pkl');K7=['Vàng phá vùng Á','USDJPY phá vùng Á','NAS100 vùng nhiễu','NAS100 trước giờ mở cửa','NAS100 ICT 10h','SP500 ICT 10h','USDJPY giờ chốt Tokyo']
days=pd.bdate_range('2010-12-15','2026-10-09');B=T8[T8.model.isin(K7)].pivot_table(index='day',columns='model',values='R',aggfunc='sum').reindex(days).fillna(0)
X=np.c_[np.ones(len(B)),B.values]
def alpha(f,c='b3'):
    f=f.copy();f['day']=pd.to_datetime(f.sid,unit='D');y=f.groupby('day')[c].sum().reindex(days).fillna(0).values
    b,_,_,_=np.linalg.lstsq(X,y,rcond=None);e=y-X@b;s2=e.var()*len(y)/(len(y)-X.shape[1]);se=np.sqrt(s2*np.linalg.inv(X.T@X)[0,0]);return b[0]*261,b[0]/se,np.corrcoef(y,B['Vàng phá vùng Á'].values)[0,1]
if __name__=='__main__':
    O=[]
    for s in ('xau',):
        for tf in (3,5,10,15,30):
            for sw in (2,3,5):
                d=add(base(s,tf,sw),s);d=d[d.radr>=.05];m=d['mod'].values;day=(m>=0)&(m<900)
                for md in (0,1,3,5,6,8):
                    for cn,cd in (('ab',d['ab']==1),('ab+t60',(d['ab']==1)&(d.t60>0)),('xd+',d.xd==1),('xd+NY',(d.xd==1)&(m>=360)&(m<660)),('ab+swp',(d['ab']==1)&(d.swp==1)),('ab+disc',(d['ab']==1)&(d.pos<.5)),('ab+xd+',(d['ab']==1)&(d.xd==1)),('ab,xd0',(d['ab']==1)&(d.xd==0))):
                        f=first(d[day&(d['mode']==md)&cd])
                        if len(f)<250: continue
                        n,mm,t=st(f.b3.values,f.sid.values);p=[f[(f.y>=a)&(f.y<=b)].b3.mean() for a,b in P4[1:]];a=alpha(f);O.append((s,tf,sw,md,cn,n,mm,t,*p,*a))
    G=pd.DataFrame(O,columns='s tf sw mode c n m t p1 p2 p3 aR at corr'.split());G.to_pickle('e2.pkl');pd.set_option('display.width',220);print(G.sort_values('at',ascending=False).head(45).round(3).to_string());print(G.groupby(['c','mode'])[['m','at','corr']].mean().round(3).to_string())

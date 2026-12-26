import sys;sys.path.insert(0,'/home/claude/data/ea2')
import pickle,numpy as np,pandas as pd
V=pickle.load(open('/home/claude/data/ea2/v3.pkl','rb'));T=pd.read_pickle('/home/claude/data/ea2/tr3.pkl');OUT={}
def sim(x,shr,rk,n=8000,seed=1,lim=10,daily=5,tg=(8,5),yrs=3):
    rng=np.random.default_rng(seed);x=x.values;mu=x.mean();g=(x-mu*(1-shr))*rk;D=260*yrs;B=20;st=rng.integers(0,len(g)-B,(n,D//B));p=g[(st[:,:,None]+np.arange(B)).reshape(n,-1)]
    e=np.zeros(n);ph=np.zeros(n,int);res=np.zeros(n,int);tm=np.zeros(n)
    for k in range(p.shape[1]):
        a=res==0;e[a]+=p[a,k];bad=a&((e<=-lim)|(p[:,k]<=-daily));res[bad]=-1
        ok=a&~bad&(e>=np.where(ph==0,tg[0],tg[1]));ph[ok]+=1;e[ok]=0;fin=ok&(ph==2);res[fin]=1;tm[fin]=(k+1)/21.7
    y=p[:,:260].sum(1);return dict(p=(res==1).mean(),f=(res==-1).mean(),m=float(np.median(tm[res==1])) if (res==1).any() else None,y=y.mean(),lo=np.percentile(y,5),hi=np.percentile(y,95),neg=(y<0).mean())
if __name__=='__main__':
  for nm in ('Bộ 4 biểu đồ (đề xuất)','Chỉ vàng phá vùng Á','Bộ 5 biểu đồ, thêm USDJPY','Cũ (bản 2): ICT 10h trên NAS100 và SP500'):
      for shr in (1,.5,.25,0):
          for rk in (.15,.25,.35,.5):
              OUT[nm,shr,rk]=sim(V['DR'][nm],shr,rk)
          print(nm[:14],shr,[(rk,'đỗ %.0f%% hỏng %.0f%% %s th'%(z['p']*100,z['f']*100,'%.0f'%z['m'] if z['m'] else '-'),'năm %+.1f%% (%.1f..%.1f) âm %.0f%%'%(z['y'],z['lo'],z['hi'],z['neg']*100)) for rk,z in ((rk,OUT[nm,shr,rk]) for rk in (.15,.25,.35,.5))])
  V['MC']=OUT;pickle.dump(V,open('/home/claude/data/ea2/v3.pkl','wb'))
  g=T[(T.model=='Vàng phá vùng Á')&(T.kind=='THAT')];q=g.groupby('y').risk.quantile([.25,.5,.75,.9]).unstack();print(q.tail(5).round(1));n=T[(T.model=='NAS100 vùng nhiễu')&(T.kind=='THAT')];print(n.groupby('y').risk.median().tail(4).round(1).to_dict())
  r=g[g.ny>='2026-05-01'].risk;print('vàng 6 tháng gần nhất SL $',r.describe().round(1).to_dict(),'vốn cần cho 0,25%% ở 0,01 lot: trung vị %.0f, p90 %.0f'%(r.median()/.0025,r.quantile(.9)/.0025))
  h=g.ny.dt.hour.value_counts(normalize=True).sort_index();print(h.round(3).to_dict())

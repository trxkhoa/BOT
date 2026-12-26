import pickle,numpy as np,pandas as pd
T=pickle.load(open('../ea2/tr5.pkl','rb'));K={'Vàng phá vùng Á':'gold','USDJPY phá vùng Á':'jpy','NAS100 vùng nhiễu':'noise','NAS100 ICT 10h':'nas10','SP500 ICT 10h':'spx10'}
Z0=pd.DataFrame({v:T[T.model==k].groupby('day').R.sum() for k,v in K.items()});Z0.index=pd.to_datetime(Z0.index)
from n7 import *
d=PM('nas');d=d[d.rng<=.3].reset_index(drop=True);r,_=ap('nas',d,.5,be=1.5,off=.05);d['R']=r;d['day']=pd.to_datetime(d.sid,unit='D')
D=Z0.join(d.groupby('day').R.sum().rename('pre'),how='outer').sort_index();D=D[D.index>='2010-12-01'];D.to_pickle('kel_D.pkl')
print(len(D),'lệnh/tuần',(D.notna().sum()/len(D)*5).round(2).to_dict())
M={}
for c in D: x=D[c].dropna();mu=x.mean();m2=(x**2).mean();M[c]=(mu,m2);print(f'{c:6s} n{len(x):5d} TB {mu:+.3f} E[R²] {m2:.2f} f*={mu/m2:.1%} (±{x.std()/len(x)**.5/m2:.1%}) | một nửa lợi thế: {mu/2/m2:.1%} | thắng {(x>0).mean():.0%} b={x[x>0].mean()/-x[x<0].mean():.2f} Kelly p-q/b={(x>0).mean()-(x<0).mean()/(x[x>0].mean()/-x[x<0].mean()):.1%}')
X=D.fillna(0).values;n=X.shape[0];mu=X.mean(0);C=X.T@X/n;fm=np.linalg.solve(C,mu);print('Kelly đồng thời',dict(zip(D.columns,(100*fm).round(1))));single=mu/np.diag(C);print('đơn lẻ',dict(zip(D.columns,(100*single).round(1))),'tỷ lệ',(fm/single).round(2))

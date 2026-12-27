from q2 import *
A=pickle.load(open('q3.pkl','rb'));k='3R/1'
print('== có/không có mục tiêu thanh khoản phía trước (đỉnh/đáy ngày hoặc swing H1 chưa quét, cách từ 3R)')
F={}
for x in A:
    a=A[x];n=a['n'];i=n.index(k);y=a['d'].y.values;sr=a['SR'][k];z=a['r'][:,i];w=a['rm'][:,n.index('v5.30')];o=[]
    for v in (z,w):
        for f in ((2005,2009),(2010,2018),(2019,2022),(2023,2026)):
            m=(y>=f[0])&(y<=f[1]);c,b=v[m&(sr<3)],v[m&(sr==3)];o.append('%+.2f/%+.2f(%d)'%(c.mean() if len(c) else 0,b.mean() if len(b) else 0,len(b)))
        o.append('|')
    c,b=w[sr<3],w[sr==3];tt=(c.mean()-b.mean())/np.sqrt(c.var()/len(c)+b.var()/max(len(b),1)) if len(b)>20 else 0
    print('%-32s'%x,'yên',' '.join(o[:4]),'| 5.30',' '.join(o[5:9]),'t chênh %.1f'%tt,'| mua không mục tiêu %.0f%%'%(100*((sr==3)&(a['d'].dir.values>0)).sum()/max((sr==3).sum(),1)))
print('\n== Kelly theo RR: lợi thế và E[R2] theo nhóm RR (để yên)')
R=[];
for x in A:
    if 'Oanda' in x: continue
    a=A[x];i=a['n'].index(k);z=a['r'][:,i];rr=abs(a['TP'][k]-a['d'].plan.values)/a['risk'];y=a['d'].y.values;mu,m2=z.mean(),(z**2).mean()
    q=pd.qcut(rr,3,labels=False,duplicates='drop');out=[]
    for g in range(3):
        m=q==g;out.append('RR%.1f %+.3f/%.1f f=%.3f'%(np.median(rr[m]),z[m].mean(),(z[m]**2).mean(),z[m].mean()/(z[m]**2).mean()))
    print('%-26s'%x,' | '.join(out),'chung f=%.3f'%(mu/m2));R.append((x,rr,z,y))
# cỡ lệnh theo RR học trên 2010-18, thử trên 2019-26: f(RR nhóm) so với f chung; thước đo = tổng log tăng trưởng xấp xỉ f*mu - f^2*m2/2
g0=g1=0
for x,rr,z,y in R:
    tr=y<=2018;q=np.quantile(rr[tr],[1/3,2/3]);b=np.digitize(rr,q);f0=max(z[tr].mean()/(z[tr]**2).mean(),0)/2
    f=np.array([max(z[tr&(b==j)].mean()/(z[tr&(b==j)]**2).mean(),0)/2 for j in range(3)]);zz=z[~tr];bb=b[~tr];a0=(f0*zz-f0**2*zz**2/2).sum();a1=(f[bb]*zz-f[bb]**2*zz**2/2).sum();g0+=a0;g1+=a1;print('   %-26s 2019-26 tăng trưởng log: cỡ chung %+.3f, theo RR %+.3f'%(x,a0,a1))
print('   tổng: cỡ chung %+.3f, theo RR %+.3f'%(g0,g1))

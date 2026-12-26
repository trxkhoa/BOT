from ctx import *
import itertools
R_=[]
H1={s:htf(np.fromfile(s+'.bin',dtype=DT),1440,1080) for s in ('xau','nas','spx','jpy')}
def feat(s,H,mode,tf):
    d=CR(s,H=H,mode=mode,tf=tf,bp=BP[s]).copy();h=H1[s];j=np.maximum(np.searchsorted(h.t1.values,d.t.values,side='right')-1,0);d['b']=h.brk.values[j]*d.dir;d['cr']=h.crt.values[j]*d.dir;return d
for H,mode,tf in ((240,0,15),(240,1,15),(240,1,5),(1440,1,15),(1440,1,5),(60,0,15)):
    for s in ('xau','nas','spx','jpy'):
        d=feat(s,H,mode,tf)
        KS=[('mọi giờ',d.k>=0)]+([('nến 1h',d.k==2),('nến 5h',d.k==3),('nến 9h',d.k==4)] if H==240 else [('phiên London',d['mod'].between(120,300)),('phiên NY',d['mod'].between(510,690))])
        BS=[('mọi bias',d.k>=0),('D1 thuận',(d.b>0)|(d.cr>0)),('không ngược D1',d.b>=0)]
        AS=[('không ABS',d.k>=0),('ABS (KL>=1.5, đóng nửa trên)',(d.pr>=1.5)&(d.cp>=.5)),('KL>=2',d.pr>=2)]
        LS=[('mọi mức',d.k>=0),('tại PDH/PDL',d.pdx==1)]
        for (a,x),(b,y),(c,z),(e,w) in itertools.product(KS,BS,AS,LS):
            m=x&y&z&w;u=d[m]
            for col in ('r2','rt','ropp'):
                q=u[u[col].notna()];i=q[q.y<=2018];o=q[q.y>=2019]
                if len(i)<120: continue
                R_.append((s,H,mode,tf,a,b,c,e,col,len(i),i[col].mean(),st(i,col)[2],len(o),o[col].mean(),st(o,col)[2]))
R_=pd.DataFrame(R_,columns='s H mode tf gio bias abs muc tp nI rI tI nO rO tO'.split());R_.to_pickle('crtgrid.pkl')
print('số tổ hợp',len(R_),'tổ hợp dương IS',(R_.rI>0).mean().round(3),'t IS>=2:',(R_.tI>=2).sum(),'trong đó OOS dương',(R_[R_.tI>=2].rO>0).mean())
print(R_.sort_values('tI',ascending=False).head(25).round(3).to_string())
print('Tương quan IS-OOS',R_[['rI','rO']].corr().iloc[0,1])
for a in ('không ABS','ABS (KL>=1.5, đóng nửa trên)','KL>=2'): q=R_[R_['abs']==a];print(a,'TB IS %.3f OOS %.3f'%(q.rI.mean(),q.rO.mean()))

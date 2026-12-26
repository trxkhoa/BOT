import numpy as np,pandas as pd,subprocess
D=pd.read_pickle('kel_D.pkl');X=D.fillna(-999).values.astype(float);X.tofile('kel_X.bin');n,k=X.shape
F=[D[c].mean()/2/(D[c]**2).mean() for c in D];print('f (nửa lợi thế)',np.round(F,4))
def run(kind,p,cap,L,yr,es): o=subprocess.run(['./kelsim','kel_X.bin',str(k),str(n),str(kind),str(p),str(cap),str(L),str(yr),'20000',str(es)]+[str(x) for x in F],capture_output=True,text=True).stdout.split();return [float(x) for x in o]
for es in (1,.5,0):
    print(f'\n== lợi thế thật = {es:.0%} số đo 16 năm; 1 năm; sàn lỗ 10%, khóa');print('cách                           vốn giữa  xấu 5%  DD giữa  DD 95%  chạm -10%  khóa  đạt +8% trước -10%')
    for nm,a in (('cố định 0,15%',(0,.0015,1,.10)),('cố định 0,25%',(0,.0025,1,.10)),('cố định 0,5%',(0,.005,1,.10)),('cố định 1%',(0,.01,1,.10)),('Kelly toàn vốn x0,25 trần1%',(2,.25,.01,.10)),('Kelly phần lỗ 8% x0,25',(1,.25,.005,.08)),('Kelly phần lỗ 8% x0,5',(1,.5,.005,.08)),('Kelly phần lỗ 8% x0,75',(1,.75,.005,.08)),('Kelly phần lỗ 8% x1',(1,1,.005,.08)),('Kelly phần lỗ 8% x2',(1,2,.01,.08))):
        r=run(*a,1,es);print(f'{nm:30s} {r[0]-1:+7.1%} {r[1]-1:+7.1%} {r[2]:7.1%} {r[3]:7.1%} {r[4]:8.1%} {r[5]:7.1%} {r[6]:7.1%}')

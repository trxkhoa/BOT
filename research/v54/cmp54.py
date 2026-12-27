# Bot (v5.40, để yên) so với bản phát lại viết riêng
from q3 import *
from cmp53 import FN,E2
A=pickle.load(open('q3.pkl','rb'));MP={'Vàng phá vùng Á':'xau','USDJPY phá vùng Á':'jpy','NAS100 vùng nhiễu':'nas','NAS100 trước giờ mở cửa':'pre','NAS100 ICT 10h':'nasict','SP500 ICT 10h':'spxict','USDJPY giờ chốt: mua':'fx_uj','USDJPY giờ chốt: bán':'fx_uj','Vàng SMC2':'smc_xau','Vàng SMC3':'smc_xau','NAS100 SMC1':'smc_nas','SP500 SMC1 mua':'smc_spx'};O={};D_=[]
for n,f in MP.items():
    b={};tp={}
    for l in open(E2+f'v54/{f}.csv',encoding='utf-8-sig'):
        p=l.rstrip('\r\n').split(';')
        if p[0]=='KETQUA' and p[4]=='THAT': b[p[1].split('-',1)[1]]=float(p[3])
        if p[0]=='PHANTICH' and p[5]=='VAOLENH': tp[p[1].split('-',1)[1]]=float(p[22])
    a=A[n];d=a['d'];ids=d.id.str.split('-',n=1).str[1].values;r=a['r'][:,a['n'].index('3R/1')];T=a['TP']['3R/1'];k=[i for i,x in enumerate(ids) if x in b];x=np.array([r[i]-b[ids[i]] for i in k]);same=np.mean([abs(T[i]-tp[ids[i]])<.0006*T[i]/10 for i in k]);D_.append(x);print('%-26s chung %d/%d lệch TB %.3f, >0,2R %.1f%%, cùng TP %.1f%%'%(n,len(k),len(ids),abs(x).mean(),100*(abs(x)>.2).mean(),100*same))
x=np.concatenate(D_);print(len(x),'lệch TB tuyệt đối %.3f, chênh TB %.4f, >0,2R %.1f%%'%(abs(x).mean(),x.mean(),100*(abs(x)>.2).mean()));pickle.dump((len(x),abs(x).mean(),x.mean(),(abs(x)>.2).mean()),open('cmp54.pkl','wb'))

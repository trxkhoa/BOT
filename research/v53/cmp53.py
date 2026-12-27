from T import *
FN={'Vàng phá vùng Á':'xau','USDJPY phá vùng Á':'jpy','NAS100 vùng nhiễu':'nas','NAS100 trước giờ mở cửa':'pre','NAS100 ICT 10h':'nasict','SP500 ICT 10h':'spxict','USDJPY giờ chốt Tokyo':'fx_uj','Vàng SMC':'smc_xau','NAS100 SMC':'smc_nas','SP500 SMC (chỉ mua)':'smc_spx'}
def st(d):
    r=d.R.values;y=d.y.values;f=lambda a,b:(r[(y>=a)&(y<=b)].mean(),tst(r[(y>=a)&(y<=b)]))
    return '%5d %+.3f t%5.2f thắng%3.0f%% TP%4.1f%% | 10-18 %+.3f %5.2f | 19-22 %+.3f %5.2f | 23-26 %+.3f %5.2f | E[R2] %.2f'%(len(r),r.mean(),tst(r),100*(r>.02).mean(),100*(d.how=='TP').mean(),*f(2010,2018),*f(2019,2022),*f(2023,2026),(r**2).mean())
if __name__=='__main__':
    for n,f in FN.items():
        a,b=load('v52/'+f),load('v53/'+f);print(n);print('   v5.20',st(a));print('   v5.30',st(b))
        t=0
        for l in open(E2+f'v53/{f}.csv',encoding='utf-8-sig'):
            p=l.split(';')
            if p[0]=='PHANTICH' and p[5]=='VAOLENH' and float(p[22])<=0: t+=1
        d=b;rr=0;print('   lệnh thật không có TP:',t)

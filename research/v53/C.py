from A import *
GR={'Phá vùng Á':['Vàng phá vùng Á','USDJPY phá vùng Á','Vàng phá vùng Á (Oanda)'],'Vùng nhiễu':['NAS100 vùng nhiễu','NAS100 vùng nhiễu (Oanda)'],'Trước giờ mở cửa':['NAS100 trước giờ mở cửa','NAS100 trước giờ mở cửa (Oanda)'],'ICT 10h':['NAS100 ICT 10h','SP500 ICT 10h','NAS100 ICT 10h (Oanda)','SP500 ICT 10h (Oanda)'],'SMC1':['NAS100 SMC1','SP500 SMC1 mua','NAS100 SMC1 (Oanda)','SP500 SMC1 mua (Oanda)'],'SMC2':['Vàng SMC2','Vàng SMC2 (Oanda)'],'SMC3':['Vàng SMC3','Vàng SMC3 (Oanda)'],'Chốt mua':['USDJPY giờ chốt: mua'],'Chốt bán':['USDJPY giờ chốt: bán']}
def base(nm): return BASE[nm.replace(' (Oanda)','')]
if __name__=='__main__':
    for gn,L in GR.items():
        gs=[G(n) for n in L];b=base(L[0]);S,B,T=gs[0]['S'],gs[0]['B'],gs[0]['T'];a,c=S.index(b[0]),B.index(b[1])
        print('\n==',gn,'SL',b[0],b[1]);print('%-22s'%'TP',*['%-26s'%n[-26:] for n in L],' gộp t  so không TP  TBR')
        z=None
        for t in range(len(T)):
            o=[];tt=[];av=[];w=[]
            for g in gs:
                x=g['r'][:,a,c,t];y=g['d'].y.values;m=y>=2019;o.append('%+.3f t%5.2f 19+%5.2f h%2.0f%% '%(x.mean(),tst(x),tst(x[m]) if m.sum()>30 else 0,100*(g['h'][:,a,c,t]==3).mean()));tt.append(tst(x));av.append(x.mean())
            p=(np.array(tt)**2).sum()**.5 if min(tt)>0 else np.sum(tt)/len(tt)**.5; z=z or p
            print('%-22s'%T[t],*['%-26s'%q for q in o],'%6.2f  %5.0f%%  %.3f'%(p,100*p/z,np.mean(av)))

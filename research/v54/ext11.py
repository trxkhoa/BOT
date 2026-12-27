from final11 import *
import glob,os
O={}
def rd(f):
    L=[l.rstrip('\r\n').split(';') for l in open(f,encoding='utf-8-sig') if l.startswith('KETQUA')];return L
print('== khởi động lại')
tot=same=0
for f in sorted(glob.glob(P_+'v54/rs_*_r.csv')):
    a={x[1]+x[4]:x for x in rd(f.replace('_r.csv','.csv'))};b={x[1]+x[4]:x for x in rd(f)};k=set(a)|set(b);eq=sum(1 for z in k if z in a and z in b and abs(float(a[z][3])-float(b[z][3]))<.0021);tot+=len(k);same+=eq;print('  ',os.path.basename(f)[3:-6],len(a),len(b),eq,[ (a.get(z,['']*4)[3],b.get(z,['']*4)[3],z) for z in k if not(z in a and z in b and abs(float(a[z][3])-float(b[z][3]))<.0021)][:3])
print('  giống',same,'/',tot);O['rs']=(same,tot)
print('== giá ngẫu nhiên');RN={}
for f in sorted(glob.glob(P_+'v54r/*.csv')):
    r=np.array([float(x[3]) for x in rd(f) if x[4]=='THAT']);
    if len(r)>30: RN[os.path.basename(f)[:-4]]=(len(r),r.mean(),r.mean()/r.std()*len(r)**.5);print('  ',os.path.basename(f)[:-4],len(r),'%+.3f t%.1f'%RN[os.path.basename(f)[:-4]][1:])
O['rn']=RN
print('== Oanda và phí gấp đôi')
o=loadall('v54o',[x for x in F10 if x[0] in('xau','nas','pre','nasict','spxict','smc_xau','smc_nas','smc_spx')]);c=loadall('v54c',[x for x in F10 if x[0] not in('fx_ej','fx_gj')]);b=loadall('v54',[x for x in F10 if x[0] not in('fx_ej','fx_gj')]);o0=loadall('v53o',[x for x in F10 if x[0] in('xau','nas','pre','nasict','spxict','smc_xau','smc_nas','smc_spx')]);c0=loadall('v53c',[x for x in F10 if x[0] not in('fx_ej','fx_gj')])
ts=lambda r:(len(r),r.mean(),r.mean()/r.std()*len(r)**.5)
for n in b:
    O['o',n]=ts(o[n].R) if n in o else None;O['c',n]=ts(c[n].R);O['b',n]=ts(b[n].R);O['o0',n]=ts(o0[n].R) if n in o0 else None;O['c0',n]=ts(c0[n].R)
    print('  %-26s gốc %+.3f t%.1f | phí x2 %+.3f t%.1f (5.30 %+.3f) | Oanda %s'%(n,*O['b',n][1:],*O['c',n][1:],O['c0',n][1],'%+.3f t%.1f (5.30 %+.3f t%.1f)'%(*O['o',n][1:],*O['o0',n][1:]) if n in o else '-'))
e=load('v54/smc_eu','eu','EURUSD');e=e[e.kind=='THAT'];O['eu']=ts(e.R);print('EURUSD',O['eu'])
print('== lệnh không TP / TP sai phía')
bad=n=0;src={}
for f in glob.glob(P_+'v54/*.csv'):
    for l in open(f,encoding='utf-8-sig'):
        if not l.startswith('PHANTICH'): continue
        p=l.rstrip('\r\n').split(';')
        if p[5]!='VAOLENH': continue
        n+=1;en,sl,tp=map(float,p[20:23]);d=1 if en>sl else -1
        if tp<=0 or d*(tp-en)<=0 or abs(tp-en)<.8*abs(en-sl): bad+=1
        m=p[31];k='tuần' if ('tuần' in m) else 'H1' if 'H1' in m else 'ngày' if m.startswith('thanh khoản') else 'phương pháp';src[k]=src.get(k,0)+1;
        if 'ngoài tầm' in m: src['ngoài tầm']=src.get('ngoài tầm',0)+1
print('  lệnh',n,'lỗi TP',bad,{k:round(v/n,3) for k,v in src.items()});O['tp']=(n,bad,src)
pickle.dump(O,open('ext11.pkl','wb'))

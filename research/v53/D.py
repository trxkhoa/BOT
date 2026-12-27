from C import *
def show(L,cells):
    gs=[G(n) for n in L]
    for (s,e,t) in cells:
        o=[];tt=[]
        for g in gs:
            a,c,k=g['S'].index(s),g['B'].index(e),g['T'].index(t);x=g['r'][:,a,c,k];y=g['d'].y.values;h=(g['h'][:,a,c,k]==3).mean();q=[tst(x[(y>=u)&(y<=v)]) if ((y>=u)&(y<=v)).sum()>20 else 0 for u,v in PER];tt.append(tst(x));o.append('%+.3f t%5.2f [%5.2f %5.2f %5.2f %5.2f] thắng%3.0f%% TP%3.0f%% '%(x.mean(),tst(x),*q,100*(x>.05).mean(),100*h))
        print('%-10s %-15s %-18s'%(s,e,t),'|'.join(o),'gộp %.2f'%((np.array(tt)**2).sum()**.5 if min(tt)>0 else 0))
print('TRƯỚC GIỜ MỞ CỬA');show(GR['Trước giờ mở cửa'],[(s,e,t) for s in ('0.75 vùng','1 vùng','1.25 vùng','1.5 vùng','0.2 ADR','0.3 ADR','0.4 ADR','0.5 ADR') for e in ('Về entry 1R','Về entry 1,5R','Chạy theo 1R') for t in ('Vùng 7×','ADR từ entry 1.25×')])
print('CHỐT MUA');show(GR['Chốt mua'],[(s,e,t) for s in ('0.3 ADR','0.4 ADR','0.5 ADR','0.75 ADR') for e in ('Về entry 1,5R',) for t in ('Không TP','ADR phiên 1×','ADR phiên 1.5×','ADR phiên 2×','ADR từ entry 0.5×','ADR từ entry 0.75×','ADR từ entry 1×','2R')])
print('CHỐT BÁN');show(GR['Chốt bán'],[(s,e,t) for s in ('0.15 ADR','0.2 ADR','0.25 ADR','0.3 ADR') for e in ('Về entry 1,5R',) for t in ('Không TP','ADR phiên 0.75×','ADR phiên 1×','ADR phiên 1.5×')])
print('VÙNG NHIỄU');show(GR['Vùng nhiễu'],[(s,e,t) for s in ('0.15 ADR','0.2 ADR','0.25 ADR','0.3 ADR','0.4 ADR') for e in ('Chạy theo 1R','Chạy theo 1,5R') for t in ('Không TP','ADR từ entry 0.5×','ADR từ entry 0.75×','ADR phiên 1.5×')])
print('ICT10');show(GR['ICT 10h'],[(s,e,t) for s in ('0.75 gốc','1 gốc','1.25 gốc') for e in ('Về entry 1,5R','Chạy theo 1R','Chạy theo 1,5R') for t in ('2R','Ngày trước 0.5')])
print('SMC1');show(GR['SMC1'],[(s,e,t) for s in ('1 gốc','1.25 gốc','1.5 gốc') for e in ('Về entry 2R','Về entry 3R') for t in ('Ngày trước 1','Ngày trước 0.25')])
print('SMC2');show(GR['SMC2'],[(s,e,t) for s in ('1 gốc','1.25 gốc') for e in ('Không dời','Về entry 2R','Về entry 3R') for t in ('Vùng 2×','Vùng 5×','Vùng 6×','ADR phiên 1×')])
print('Á');show(GR['Phá vùng Á'],[(s,e,t) for s in ('0.75 vùng','1 vùng','1.25 vùng') for e in ('Về entry 1,5R','Về entry 2R','Chạy theo 1,5R') for t in ('Vùng 1×','Vùng 6×','ADR phiên 1×')])

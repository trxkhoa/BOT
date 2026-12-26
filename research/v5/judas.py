from n7 import *
import pickle
o=[]
for lab,ss,a in (('NAS100',('nas',),510),('SP500',('spx',),510),('Giá ngẫu nhiên',('rnas','rn11','rn12','rn13','rn14'),510),('NAS100, vùng 7:00-9:30',('nas',),420),('Giá ngẫu nhiên, vùng 7:00-9:30',('rnas','rn11','rn12','rn13','rn14'),420)):
    d=pd.concat([PM(s,bp=0.,slip=0.,a=a) for s in ss]);hit=(d.rt<=-.98).mean();fwd=(d.rt>0).mean();o.append([lab,int(len(d)),float(hit),float(fwd),float(d.rt.mean())]);print(o[-1])
O=pickle.load(open('../ea2/lib7.pkl','rb'));O['judas']=o;pickle.dump(O,open('../ea2/lib7.pkl','wb'));print(O['org'])

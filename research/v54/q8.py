# Bảng cho Excel: các quy tắc chọn mục tiêu, gộp 12 mô hình, để yên
from q3 import *
A3=pickle.load(open('q3.pkl','rb'));A2=pickle.load(open('q2.pkl','rb'));base=[x for x in A3 if 'Oanda' not in x];oa=[x for x in A3 if 'Oanda' in x];O=[]
def row(lab,get_):
    T=lambda ns,f:(sum(max(tst(get_(x)[0][f(get_(x)[2])]),0)**2 for x in ns))**.5;R=np.concatenate([get_(x)[0] for x in base]);H=np.concatenate([get_(x)[1] for x in base])
    z=dict(lab=lab,n=len(R),avg=R.mean(),win=(R>.02).mean(),hit=(H==3).mean(),t=T(base,lambda y:y>0),t10=T(base,lambda y:y<=2018),t19=T(base,lambda y:y>=2019),to=T(oa,lambda y:y>0),ry=R.sum()/16);O.append(z);print({k:(round(float(v),3) if k!='lab' else v) for k,v in z.items()})
g3=lambda k,q='r':(lambda x:(A3[x][q][:,A3[x]['n'].index(k)],A3[x]['h' if q=='r' else 'hm'][:,A3[x]['n'].index(k)],A3[x]['d'].y.values))
g2=lambda k:(lambda x:(A2[x][4][:,A2[x][6].index(k)],A2[x][5][:,A2[x][6].index(k)],A2[x][0].y.values))
row('Không TP',g3('Không TP'))
for m in (1,2,3,4,6): row(f'Vùng gần nhất cách từ {m}R',g2(f'H gần ≥{m}R'))
row('Vùng xa nhất trong 1 ngày, từ 3R (bản 5.40)',g3('3R/1'))
row('Như trên, từ 2R',g3('2R/1'));row('Như trên, từ 4R',g3('4R/1'))
row('TP theo phương pháp (bản 5.30), để yên',g3('v5.30'));row('TP theo phương pháp (bản 5.30), có dời SL',g3('v5.30','rm'));row('TP thanh khoản, có dời SL',g3('3R/1','rm'))
for k in (2,3,6): row(f'TP cố định {k}R',g2(f'{k}R'))
pickle.dump(O,open('q8.pkl','wb'))

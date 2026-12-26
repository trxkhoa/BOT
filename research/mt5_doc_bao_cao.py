import openpyxl,pandas as pd,numpy as np,warnings;warnings.filterwarnings('ignore')
w=openpyxl.load_workbook(__import__('sys').argv[1],data_only=True).active
rows=list(w.iter_rows(values_only=True))
i=[k for k,r in enumerate(rows) if r[0]=='Deals'][0]
h=rows[i+1];print(h);D=pd.DataFrame([r for r in rows[i+2:] if r[0]],columns=[str(x) if x else f'c{j}' for j,x in enumerate(h)])
print(D.head(5).to_string());print(D.tail(3).to_string())
D.to_pickle('deals.pkl')
O=[r for r in rows[[k for k,r in enumerate(rows) if r[0]=='Orders'][0]+2:i] if r[0]]
pd.DataFrame(O).to_pickle('orders.pkl');print(len(O),O[0])

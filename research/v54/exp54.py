import pickle,csv,pandas as pd,numpy as np
E='/home/claude/data/ea2/';T='/home/claude/data/tp/';O='/home/claude/ict-mt5-bot/results/v5.40/';L=lambda p:pickle.load(open(p,'rb'));f4=lambda x:round(float(x),4)
F={'Vàng phá vùng Á':'xau','USDJPY phá vùng Á':'jpy','NAS100 vùng nhiễu':'nas','NAS100 trước giờ mở cửa':'pre','NAS100 ICT 10h':'nasict','SP500 ICT 10h':'spxict','USDJPY giờ chốt Tokyo':'fx_uj','EURJPY giờ chốt Tokyo':'fx_ej','GBPJPY giờ chốt Tokyo':'fx_gj','Vàng SMC':'smc_xau','NAS100 SMC':'smc_nas','SP500 SMC (chỉ mua)':'smc_spx'}
def w(n,h,R):
    with open(O+n,'w',newline='',encoding='utf-8') as g: c=csv.writer(g,lineterminator='\n');c.writerow(h);c.writerows(R)
R=[]
for m,f in F.items():
    P={}
    for l in open(E+f'v54/{f}.csv',encoding='utf-8-sig'):
        p=l.rstrip('\r\n').split(';')
        if p[0]=='PHANTICH' and p[5]=='VAOLENH': P[p[1]]=p
        if p[0]=='KETQUA' and p[4]=='THAT': q=P[p[1]];R.append([m,p[1],p[5],p[6],p[7],q[21],q[22],p[8],p[9],p[3],p[10],p[11],p[14],q[31]])
w('lenh.csv','bieu_do,ma,vao_utc,ra_utc,gia_vao,sl,tp,gia_ra,cach_thoat,R,mfe,mae,nhan,moc_tp'.split(','),R);print(len(R))
V=L(E+'v11.pkl');NM={0:'0 theo phương pháp, có dời SL (v5.30)',1:'1 đặt rồi để yên',2:'2 thanh khoản, có dời SL'}
w('ba_cach_thoat.csv','inp_exit,bo,so_lenh,R_moi_nam,R_moi_nam_tu_2023,tb_R,ty_le_thang,cham_tp,t,sut_lon_nhat_R,chuoi_thua,thang_am'.split(','),[[NM[k],b,p['n']]+[f4(p[x]) for x in ('ry','r23','avg','win','tp','t','dd')]+[int(p['st']),f4(p['mneg'])] for (k,b),p in V['P'].items()])
w('tung_bieu_do.csv','inp_exit,bieu_do,so_lenh,tb_R,t,ty_le_thang,cham_tp,E_R2,2005_2009,2010_2018,2019_2022,2023_2026'.split(','),[[NM[k],n,int(s['n'])]+[f4(s[x]) for x in ('avg','t','win2','tp','m2')]+[f4(x) if x==x else '' for x in s['p4']] for k,S in V['S'].items() for n,s in S.items()])
w('chon_vung.csv','cach_dat_tp,so_lenh,tb_R,ty_le_thang,cham_tp,t_gop,t_2010_2018,t_2019_2026,t_oanda,R_moi_nam'.split(','),[[z['lab'],z['n']]+[f4(z[x]) for x in ('avg','win','hit','t','t10','t19','to','ry')] for z in L(T+'q8.pkl')])
NQ=['Vàng phá vùng Á','USDJPY phá vùng Á','NAS100 vùng nhiễu','NAS100 trước giờ mở cửa','NAS100 ICT 10h','SP500 ICT 10h','USDJPY giờ chốt mua','USDJPY giờ chốt bán','Vàng SMC2','Vàng SMC3','NAS100 SMC1','SP500 SMC1 mua'];Q=L(T+'q5.pkl');G=(np.maximum(Q,0)**2).sum(0)**.5
w('thanh_khoan_so_voi_cung_khoang_cach.csv','mo_hinh,t_thanh_khoan,t_cung_khoang_cach,do_lech,so_lan_hon_tren_40'.split(','),[[n,f4(z[0]),f4(z[1:].mean()),f4(z[1:].std()),int((z[0]>z[1:]).sum())] for n,z in zip(NQ+['Gộp'],list(Q)+[G])])
R=[]
for k in (0,1,2):
    for (c,n),z in L(E+f'kel11_{k}.pkl').items():
        if c=='23': continue
        R.append([NM[k],'100000, lợi thế một nửa' if c=='half' else c,n]+[f4(z[x]) for x in ('med','p5','mn','ddm','dd95','hit','neg','n')])
w('kelly_178_giai_doan.csv','inp_exit,von,bo,lai_giua,5_xau_nhat,te_nhat,sut_giua,sut_95,cham_8,nam_lo,lenh_moi_nam'.split(','),R)
w('kelly_so_voi_co_dinh.csv','cach_von,lai_giua,5_xau_nhat,sut_95,cham_8,nam_lo,lenh_moi_nam,rui_ro_tb_pct'.split(','),[[n]+[f4(z[x]) for x in ('med','p5','dd95','hit','neg','n','rk')] for n,z in L(E+'kf11.pkl').items()])
w('thi_quy.csv','inp_exit,loi_the,von,so_bieu_do,cach_von,qua,chay,chua_xong,thang_co_quy,thang_rut_dau,thang_rut_dau_90,chay_sau_khi_co_quy,usd_moi_nam,ngay_te_nhat'.split(','),[[NM[k],*key]+[f4(z[x]) for x in ('ps','fail','stuck','tp','ty','ty90','ff','paid','wd')] for k in (0,1,2) for key,z in L(E+f'prop11_{k}.pkl').items()])
X=L(E+'ext11.pkl');R=[]
for (a,*b),z in ((k,v) for k,v in X.items() if isinstance(k,tuple)):
    if z is not None: R.append([{'o':'Oanda, để yên','o0':'Oanda, v5.30','c':'Phí gấp đôi, để yên','c0':'Phí gấp đôi, v5.30','b':'Gốc, để yên'}[a],b[0],z[0],f4(z[1]),f4(z[2])])
R+=[['Giá ngẫu nhiên, để yên',k,v[0],f4(v[1]),f4(v[2])] for k,v in X['rn'].items()]+[['EURUSD SMC, để yên','smc_eu',X['eu'][0],f4(X['eu'][1]),f4(X['eu'][2])]]
w('kiem_tra.csv','phep_thu,bieu_do,so_lenh,tb_R,t'.split(','),R)

import sys;sys.path.insert(0,'/home/claude/data/tp')
from T import *
def tf(d,s=None): j=d.t.values+9*3600;return j//86400*86400+np.where(d.dir>0,595,900)*60-9*3600
def rngtp(edge,W,ks,dr,pre): return {f'{pre} {k:g}×':edge+dr*k*W for k in ks}
def common(d):
    dr=d.dir.values;base=np.where(dr>0,d.sl_,d.sh)
    o={f'ADR phiên {k:g}×':base+dr*k*d.adr.values for k in KA};o.update({f'ADR từ entry {k:g}×':d.plan.values+dr*k*d.adr.values for k in KE});return o
def m_asia(d):
    dr=d.dir.values;W=(d.c1h-d.c1l).values;edge=np.where(dr>0,d.c1h,d.c1l);T=rngtp(edge,W,(1,1.5,2,2.5,3,4,5,6,7,8,10),dr,'Vùng');T.update(common(d))
    S={f'{k:g} vùng':edge-dr*k*W for k in (.5,.75,1,1.25,1.5)};S.update({f'{k:g} ADR':d.plan.values-dr*k*d.adr.values for k in (.15,.2,.3,.4,.5)});return S,T
def m_pre(d):
    dr=d.dir.values;S,T=m_asia(d);on=np.where(dr>0,d.sh,d.sl_);return S,T
def m_noise(d):
    dr=d.dir.values;W=((d.c1h-d.c1l)/2).values;edge=np.where(dr>0,d.c1h,d.c1l);T=rngtp(edge,W,(.5,1,1.5,2,3,4),dr,'Biên');T.update(common(d))
    return {f'{k:g} ADR':d.plan.values-dr*k*d.adr.values for k in (.15,.2,.25,.3,.4,.5,.6)},T
def m_fix(d):
    dr=d.dir.values;W=(d.sh-d.sl_).values;T=common(d);T.update({f'ADR từ entry {k:g}×':d.plan.values+dr*k*d.adr.values for k in (.15,.2,.4,.6)})
    return {f'{k:g} ADR':d.plan.values-dr*k*d.adr.values for k in (.1,.15,.2,.25,.3,.4,.5,.75)},T
def scl(d,ks,pre='gốc'): return {f'{k:g} {pre}':d.plan.values-d.dir.values*k*abs(d.plan-d.sl0).values for k in ks}
def m_ict(d):
    dr=d.dir.values;W=(d.pdh-d.pdl).values;sw=np.where(dr>0,d.pdl,d.pdh);T={f'Ngày trước {k:g}':sw+dr*k*W for k in (.25,.5,.75,1,1.5)};T.update(common(d));return scl(d,(.5,.75,1,1.25,1.5,2)),T
def m_smc1(d): S,T=m_ict(d);return S,T
def m_smc2(d):
    dr=d.dir.values;W=(d.c1h-d.c1l).values;edge=np.where(dr>0,d.c1h,d.c1l);T=rngtp(edge,W,(1,1.5,2,2.5,3,4,5,6,7,8,10),dr,'Vùng');T.update(common(d));return scl(d,(.75,1,1.25,1.5,2,3)),T
def m_smc3(d):
    dr=d.dir.values;W=(d.c1h-d.c1l).values;edge=np.where(dr>0,d.c1h,d.c1l);T=rngtp(edge,W,(.25,.5,.75,1,1.5,2),dr,'Ngày trước mở rộng');T.update(common(d));return scl(d,(.75,1,1.25,1.5,2,3)),T
MD={'Vàng phá vùng Á':('v52/xau','xau',.5,m_asia,1,None),'USDJPY phá vùng Á':('v52/jpy','jpy',.7,m_asia,1,None),'NAS100 vùng nhiễu':('v52/nas','nas',.5,m_noise,2,'v53/nz_wide'),'NAS100 trước giờ mở cửa':('v52/pre','nas',.5,m_pre,2,None),
 'NAS100 ICT 10h':('v52/nasict','nas',.5,m_ict,2,None),'SP500 ICT 10h':('v52/spxict','spx',.7,m_ict,2,None),'USDJPY giờ chốt: mua':('v52/fx_uj','uj',.7,m_fix,2,tf),'USDJPY giờ chốt: bán':('v52/fx_uj','uj',.7,m_fix,2,tf),
 'Vàng SMC2':('v52/smc_xau','xau',.5,m_smc2,2,None),'Vàng SMC3':('v52/smc_xau','xau',.5,m_smc3,2,None),'NAS100 SMC1':('v52/smc_nas','nas',.5,m_smc1,2,None),'SP500 SMC1 mua':('v52/smc_spx','spx',.7,m_smc1,2,None),
 'Vàng phá vùng Á (Oanda)':('v53/vxau','vxau',.5,m_asia,1,None),'NAS100 vùng nhiễu (Oanda)':('v53/vnas','vnas',.5,m_noise,2,'v53/nz_vwide'),'Vàng SMC2 (Oanda)':('v52/smc_vxau','vxau',.5,m_smc2,2,None),'Vàng SMC3 (Oanda)':('v52/smc_vxau','vxau',.5,m_smc3,2,None),'NAS100 SMC1 (Oanda)':('v52/smc_vnas','vnas',.5,m_smc1,2,None),'SP500 SMC1 mua (Oanda)':('v52/smc_vspx','vspx',.7,m_smc1,2,None),
 'NAS100 trước giờ mở cửa (Oanda)':('v53/vpre','vnas',.5,m_pre,2,None),'NAS100 ICT 10h (Oanda)':('v53/vnasict','vnas',.5,m_ict,2,None),'SP500 ICT 10h (Oanda)':('v53/vspxict','vspx',.7,m_ict,2,None),
 'EURUSD SMC1':('v52/smc_eu','eu',.8,m_smc1,2,None),'EURUSD SMC2':('v52/smc_eu','eu',.8,m_smc2,2,None),'EURUSD SMC3':('v52/smc_eu','eu',.8,m_smc3,2,None)}
def get(nm):
    fn,s,bp,fm,em,te=MD[nm];d=load(fn)
    if 'SMC' in nm: d=d[d.type==15+int(nm.split('SMC')[1][0])]
    if nm.endswith('mua') or 'mua (' in nm: d=d[d.dir>0]
    if nm.endswith('bán'): d=d[d.dir<0]
    d=feat(d.reset_index(drop=True),s);d=d[d.adr.notna()].reset_index(drop=True)
    if te is None: t=day_end(d,s)
    elif callable(te): t=te(d)
    else:
        w=load(te,('THAT','AO'));w=dict(zip(w.id.str.split('-',n=1).str[1],w.te));t=d.id.str.split('-',n=1).str[1].map(w).values;ok=~np.isnan(t.astype(float));print(nm,'thiếu giờ thoát',(~ok).sum());d=d[ok].reset_index(drop=True);t=t[ok].astype('int64')
    S,T=fm(d);return d,s,bp,em,t,S,T
def run(nm):
    f=f'/home/claude/data/tp/g_{nm.replace(" ","_").replace(":","")}.pkl'
    d,s,bp,em,t,S,T=get(nm);r,h,n=eng(s,d,S,T,bp,em=em,tend=t);pickle.dump(dict(d=d.drop(columns='lad'),r=r,h=h.astype('i1'),S=list(S),B=list(BE),T=n),open(f,'wb'));return f
if __name__=='__main__':
    for nm in (sys.argv[1:] or MD): run(nm);print(nm,flush=True)

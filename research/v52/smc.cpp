// Do cac quy tac SMC (BOS/CHoCH, order block, FVG trong nhip, OTE, OB + CHoCH khung nho, quet dinh/day, breaker). Moi tin hieu danh gia rieng. Trong nen: SL truoc TP.
// smc file.bin out.bin tf sw bp slip wait(nen) ltf hold(0 trong ngay,1 toi thu Sau) obm(0 nen cuc tri,1 nen nguoc mau cuoi)
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <algorithm>
using namespace std;struct B{long long t;double o,h,l,c;int sid;short mod,dow;};
static inline int rel(int m){return (m-1080+1440)%1440;}
struct Rec{long long t,te;int sid;short mod,dow;float dir,mode,typ,swp,fvg,pos,disp,leg,t60,t240,tD,rbp,radr,age,r1,r2,r3,r5,rE,rL,rrL,mfe,eq,big,b1,b15,b2,b3;};
struct Bar{double o,h,l,c;long a,e;}; // e: chi so M1 cuoi
static vector<Bar> mk(const vector<B>&b,int tf,int s){vector<Bar>v;long key=-1;for(long i=0;i<(long)b.size();i++){long k=(long)b[i].sid*2000+(tf>=1440?0:rel(b[i].mod)/tf);double o=s*b[i].o,c=s*b[i].c,h=s>0?b[i].h:-b[i].l,l=s>0?b[i].l:-b[i].h;if(k!=key){v.push_back({o,h,l,c,i,i});key=k;}else{Bar&x=v.back();x.h=max(x.h,h);x.l=min(x.l,l);x.c=c;x.e=i;}}return v;}
// xu huong cau truc cua khung lon, gia tri da biet tai tung nen M1
static vector<signed char> trend(const vector<B>&b,int tf,int sw,int s){vector<Bar>v=mk(b,tf,s);vector<signed char>T(b.size(),0);double H=1e18,L=-1e18;bool ch=1,cl=1;int tr=0;for(int j=0;j<(int)v.size();j++){
  if(!ch&&v[j].c>H){tr=1;ch=1;}if(!cl&&v[j].c<L){tr=-1;cl=1;}
  int p=j-sw;if(p>=sw){bool ph=1,pl=1;for(int q=p-sw;q<=p+sw;q++)if(q!=p){if(v[q].h>=v[p].h&&(q<p||v[q].h>v[p].h))ph=0;if(v[q].l<=v[p].l&&(q<p||v[q].l<v[p].l))pl=0;}if(ph){H=v[p].h;ch=0;}if(pl){L=v[p].l;cl=0;}}
  long e=j+1<(int)v.size()?v[j+1].e:(long)b.size()-1;for(long i=v[j].e+1;i<=e;i++)T[i]=tr;}return T;}
int main(int c,char**v){
  FILE*f=fopen(v[1],"rb");fseek(f,0,SEEK_END);long n=ftell(f)/48;rewind(f);vector<B>b(n);if(fread(b.data(),48,n,f)!=(size_t)n)return 1;fclose(f);
  int tf=atoi(v[3]),sw=atoi(v[4]);double bp=atof(v[5]),slip=atof(v[6]);int wait=atoi(v[7]),ltf=atoi(v[8]),hold=atoi(v[9]),obm=atoi(v[10]);int flat=rel(955);
  FILE*o=fopen(v[2],"wb");
  vector<long>ds;for(long i=0;i<n;i++)if(!i||b[i].sid!=b[i-1].sid)ds.push_back(i);ds.push_back(n);int D=ds.size()-1;
  vector<double>adr(n,0);{vector<double>tr;for(int d=0;d<D;d++){int q=min<int>(tr.size(),14);double a=0;if(q>=5){for(int i=0;i<q;i++)a+=tr[tr.size()-1-i];a/=q;}double h=-1e18,l=1e18;for(long i=ds[d];i<ds[d+1];i++){adr[i]=a;h=max(h,b[i].h);l=min(l,b[i].l);}if(ds[d+1]-ds[d]>=300)tr.push_back(h-l);}}
  for(int s=1;s>=-1;s-=2){
    auto O=[&](long i){return s*b[i].o;};auto H=[&](long i){return s>0?b[i].h:-b[i].l;};auto L=[&](long i){return s>0?b[i].l:-b[i].h;};
    vector<signed char>T1=trend(b,60,3,s),T4=trend(b,240,3,s),TD=trend(b,1440,2,s);
    vector<Bar>x=mk(b,tf,s),z=mk(b,ltf,s);int N=x.size();
    vector<int>zi(n);for(int j=0;j<(int)z.size();j++)for(long i=z[j].a;i<=z[j].e;i++)zi[i]=j;
    vector<double>at(N,0);{double a=0;for(int j=1;j<N;j++){double t=max(x[j].h,x[j-1].c)-min(x[j].l,x[j-1].c);a=j<20?(a*(j-1)+t)/j:a+(t-a)/20;at[j]=a;}}
    // dinh khung nho da xac nhan (2-2)
    vector<double>zp(z.size(),1e18);{double p=1e18;for(int j=4;j<(int)z.size();j++){int q=j-2;if(z[q].h>z[q-1].h&&z[q].h>z[q-2].h&&z[q].h>=z[q+1].h&&z[q].h>=z[q+2].h)p=z[q].h;zp[j]=p;}}
    auto emit=[&](long fi,double en,double sl,int mode,int typ,int swp,int fvg,double pos,double disp,int leg,long t0,double liq,int eq,bool lim,double big){
      if(fi>=n)return;int r0=rel(b[fi].mod);if(r0>=flat-30||adr[fi]<=0)return;double px=fabs(en),sp=px*bp/1e4,ep=en+sp+px*slip/1e4,R=ep-sl;if(R<=px*2e-4)return;
      Rec r;r.t=b[fi].t;r.sid=b[fi].sid;r.mod=b[fi].mod;r.dow=b[fi].dow;r.dir=s;r.mode=mode;r.typ=typ;r.swp=swp;r.fvg=fvg;r.pos=pos;r.disp=disp;r.leg=leg;long k0=max(0L,fi-1);r.t60=T1[k0];r.t240=T4[k0];r.tD=TD[k0];r.rbp=R/px*1e4;r.radr=R/adr[fi];r.age=(b[fi].t-b[t0].t)/60;r.eq=eq;r.big=big;
      double K[4]={1,2,3,5},rs[4];bool dn[4]={0};double rL=0;bool dL=liq<=ep+.5*R;r.rrL=(liq-ep)/R;if(dL)rL=NAN;double mf=0,rE=0;long y=fi;int nd=0;double BT[4]={1,1.5,2,3},bs[4]={0};bool ba[4]={0},bd[4]={0};
      for(;;y++){if(y>=n){y=n-1;rE=(O(y)-ep)/R;break;}bool end;int q=rel(b[y].mod);
        if(hold==0)end=b[y].sid!=b[fi].sid||q>=flat;else {end=(b[y].dow==5&&q>=flat&&q<1380)||(y>fi&&b[y].t-b[y-1].t>86400)||b[y].t-b[fi].t>5*86400;}
        (void)nd;bool hs=L(y)<=sl;for(int k=0;k<4;k++)if(ba[k]&&!bd[k]&&!(end&&y>fi)){double q=ep+.05*R;if(L(y)<=q){bd[k]=1;bs[k]=(min(q,O(y))-ep)/R;}}
        if(end&&y>fi){double p=O(y);if(hold==0&&b[y].sid!=b[fi].sid)p=O(y);rE=(p-ep)/R;break;}
        if(hs){double p=y==fi?sl:min(sl,O(y));rE=(p-ep)/R;break;}
        if(y>fi||!lim){double g=(H(y)-ep)/R;mf=max(mf,g);for(int k=0;k<4;k++)if(!dn[k]&&g>=K[k]){dn[k]=1;rs[k]=K[k];}if(!dL&&H(y)>=liq){dL=1;rL=(liq-ep)/R;}for(int k=0;k<4;k++)if(mf>=BT[k])ba[k]=1;}
      }
      for(int k=0;k<4;k++)if(!dn[k])rs[k]=rE;if(!dL)rL=rE;for(int k=0;k<4;k++)if(!bd[k])bs[k]=rE;r.b1=bs[0];r.b15=bs[1];r.b2=bs[2];r.b3=bs[3];r.r1=rs[0];r.r2=rs[1];r.r3=rs[2];r.r5=rs[3];r.rE=rE;r.rL=rL;r.mfe=mf;r.te=b[y].t;fwrite(&r,sizeof r,1,o);};
    // may trang thai cau truc
    double SH=1e18,SL_=-1e18,pSH=1e18,pSL=-1e18;int iH=-1,iL=-1,ipL=-1;bool ch=1,cl=1;int tr=0;
    struct Pend{double top,mid,bot,org,fv,fvs,ote,liq;long t0;int j0;int typ,swp,fvg,leg;double disp,hi,lo;bool d[5];int eq;double big;};vector<Pend>P;
    struct Brk{double top,bot;long t0;int j0;double liq;};vector<Brk>BK;  // breaker: OB giam bi pha len
    vector<pair<double,double>>OBd; vector<int>OBdj; // OB giam (trong truc lat) chua bi pha
    for(int j=2*sw+1;j<N-1;j++){
      double A=at[j];if(A<=0)continue;
      // 1. xu ly lenh cho trong nen j (dung M1), truoc khi xet nen dong
      for(long i=x[j].a;i<=x[j].e;i++){double lo=L(i);
        for(auto&p:P){
          if(!p.d[0]&&lo<=p.top){p.d[0]=1;emit(i,min(p.top,O(i)),p.bot,1,p.typ,p.swp,p.fvg,(p.top-p.lo)/(p.hi-p.lo),p.disp,p.leg,p.t0,p.hi,p.eq,1,p.big);
            // mode 5: cham OB roi CHoCH khung nho
            {double ml=1e18;int jj=zi[i];for(long y=i;y<n;){int k=zi[y];for(long u=y;u<=z[k].e;u++)ml=min(ml,L(u));if(z[k].c<p.bot)break;if(k-jj>max(120/ltf,8))break;if(k>jj&&zp[k]<1e17&&z[k].c>zp[k]&&zp[k]>ml){long fi=z[k].e+1;if(fi<n&&b[fi].sid==b[i].sid)emit(fi,O(fi),ml,5,p.typ,p.swp,p.fvg,(O(fi)-p.lo)/(p.hi-p.lo),p.disp,p.leg,p.t0,p.hi,p.eq,0,p.big);break;}y=z[k].e+1;}}}
          if(!p.d[1]&&lo<=p.mid){p.d[1]=1;emit(i,min(p.mid,O(i)),p.bot,2,p.typ,p.swp,p.fvg,(p.mid-p.lo)/(p.hi-p.lo),p.disp,p.leg,p.t0,p.hi,p.eq,1,p.big);}
          if(p.fvg&&!p.d[2]&&lo<=p.fv){p.d[2]=1;emit(i,min(p.fv,O(i)),p.org,3,p.typ,p.swp,p.fvg,(p.fv-p.lo)/(p.hi-p.lo),p.disp,p.leg,p.t0,p.hi,p.eq,1,p.big);emit(i,min(p.fv,O(i)),p.fvs,8,p.typ,p.swp,p.fvg,(p.fv-p.lo)/(p.hi-p.lo),p.disp,p.leg,p.t0,p.hi,p.eq,1,p.big);}
          if(!p.d[3]&&lo<=p.ote){p.d[3]=1;emit(i,min(p.ote,O(i)),p.org,4,p.typ,p.swp,p.fvg,(p.ote-p.lo)/(p.hi-p.lo),p.disp,p.leg,p.t0,p.hi,p.eq,1,p.big);}
        }
        for(size_t k=0;k<BK.size();k++)if(lo<=BK[k].top){emit(i,min(BK[k].top,O(i)),BK[k].bot,7,0,0,0,0,(BK[k].top-BK[k].bot)/A,j-BK[k].j0,BK[k].t0,BK[k].liq,0,1,0);BK.erase(BK.begin()+k);k--;}
      }
      for(auto&p:P)p.hi=max(p.hi,x[j].h);
      for(size_t k=0;k<P.size();k++)if(P[k].d[1]||j-P[k].j0>=wait||x[j].l<P[k].bot){P.erase(P.begin()+k);k--;}
      for(size_t k=0;k<BK.size();k++)if(j-BK[k].j0>=wait||x[j].l<BK[k].bot){BK.erase(BK.begin()+k);k--;}
      // 2. quet day swing roi dong lai tren (mode 6)
      if(iL>=0&&!cl&&x[j].l<SL_&&x[j].c>SL_)emit(x[j+1].a,O(x[j+1].a),x[j].l,6,tr>0?0:1,1,0,0,(SL_-x[j].l)/A,j-iL,x[j].e,SH,pSL>-1e17&&fabs(pSL-SL_)<.15*A,0,0);
      // 3. pha cau truc
      if(!ch&&x[j].c>SH){int typ=tr<0?1:0;tr=1;ch=1;int k=iH;for(int q=iH;q<j;q++)if(x[q].l<x[k].l)k=q;double org=x[k].l;int ob=k;if(obm){for(int q=min(k+1,j-1);q>=max(0,k-5);q--)if(x[q].c<x[q].o){ob=q;break;}}
        double hi=0;hi=x[j].h;for(int q=k;q<=j;q++)hi=max(hi,x[q].h);
        int fv=0;double fp=0,fs=0;for(int q=j;q>=k+2;q--)if(x[q].l>x[q-2].h){fv++;if(!fp){fp=x[q].l;fs=x[q-2].l;}}
        int swp=0;{double ref=(iL>=0&&iL<k)?SL_:(ipL>=0&&ipL<k?pSL:-1e18);if(iL==k)ref=pSL;if(ref>-1e17&&org<ref)swp=1;}
        double top=x[ob].h,bot=min(x[ob].l,org);double disp=(x[j].c-org)/A;double big=(x[j].c-x[j].o)/A;
        Pend p;p.top=top;p.bot=org;p.mid=(top+bot)/2;p.org=org;p.fv=fp;p.fvs=fs;p.ote=hi-.705*(hi-org);p.hi=hi;p.lo=org;p.t0=x[j].e;p.j0=j;p.typ=typ;p.swp=swp;p.fvg=fv;p.leg=j-k;p.disp=disp;p.eq=pSH<1e17&&fabs(pSH-SH)<.15*A;p.big=big;for(bool&q:p.d)q=0;
        long fi=x[j+1].a;emit(fi,O(fi),org,0,typ,swp,fv,1,disp,j-k,x[j].e,hi+1e9,p.eq,0,big);
        // SL ngan: day nen pha
        emit(fi,O(fi),min(x[j].l,x[j-1].l),9,typ,swp,fv,1,disp,j-k,x[j].e,hi+1e9,p.eq,0,big);
        if(top<x[j].c)P.push_back(p);
        // OB giam bi pha => breaker
        for(size_t k2=0;k2<OBd.size();k2++)if(x[j].c>OBd[k2].second){BK.push_back({OBd[k2].second,OBd[k2].first,x[j].e,j,hi});OBd.erase(OBd.begin()+k2);OBdj.erase(OBdj.begin()+k2);k2--;}
      }
      if(!cl&&x[j].c<SL_){cl=1;tr=-1;P.clear();int k=iL;for(int q=iL;q<j;q++)if(x[q].h>x[k].h)k=q;OBd.push_back({x[k].l,x[k].h});OBdj.push_back(j);if(OBd.size()>6){OBd.erase(OBd.begin());OBdj.erase(OBdj.begin());}}
      // 4. swing moi
      int p=j-sw;bool ph=1,pl=1;for(int q=p-sw;q<=p+sw;q++)if(q!=p){if(x[q].h>=x[p].h&&(q<p||x[q].h>x[p].h))ph=0;if(x[q].l<=x[p].l&&(q<p||x[q].l<x[p].l))pl=0;}
      if(ph){pSH=SH;SH=x[p].h;iH=p;ch=0;}if(pl){pSL=SL_;ipL=iL;SL_=x[p].l;iL=p;cl=0;}
    }
  }
  fclose(o);}

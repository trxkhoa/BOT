// Ba thiet lap SMC cua ban 5.20, dung luat cua bot. smcx file.bin out.csv set(1|2|3) tf sw bp slip t0 t1 be minrisk
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <algorithm>
using namespace std;struct B{long long t;double o,h,l,c;int sid;short mod,dow;};
static inline int rel(int m){return (m-1080+1440)%1440;}
struct Bar{double o,h,l,c;long a,e;};
int main(int c,char**v){
  FILE*f=fopen(v[1],"rb");fseek(f,0,SEEK_END);long n=ftell(f)/48;rewind(f);vector<B>b(n);if(fread(b.data(),48,n,f)!=(size_t)n)return 1;fclose(f);
  int st=atoi(v[3]),tf=atoi(v[4]),sw=atoi(v[5]);double bp=atof(v[6]),slip=atof(v[7]);int T0=rel(atoi(v[8])),T1=rel(atoi(v[9]));double be=atof(v[10]),mr=atof(v[11]);int flat=rel(955);int wait=96;
  FILE*o=fopen(v[2],"w");fprintf(o,"t,te,sid,mod,dir,entry,risk,radr,typ,swp,R,mfe,sl\n");
  vector<long>ds;for(long i=0;i<n;i++)if(!i||b[i].sid!=b[i-1].sid)ds.push_back(i);ds.push_back(n);int D=ds.size()-1;vector<int>di(n);
  vector<double>adr(D,0),ph(D,0),pl(D,0);{vector<double>tr;double H=0,L=0;for(int d=0;d<D;d++){int q=min<int>(tr.size(),14);if(q>=14){double a=0;for(int i=0;i<q;i++)a+=tr[tr.size()-1-i];adr[d]=a/q;}ph[d]=H;pl[d]=L;double h=-1e18,l=1e18;for(long i=ds[d];i<ds[d+1];i++){di[i]=d;h=max(h,b[i].h);l=min(l,b[i].l);}if(ds[d+1]-ds[d]>=300){tr.push_back(h-l);H=h;L=l;}}}
  // dinh/day vung A va dinh/day chay tu dau phien 18:00
  vector<double>aH(D,-1e18),aL(D,1e18);vector<int>aN(D,0);for(long i=0;i<n;i++){int r=rel(b[i].mod);if(r>=120&&r<360){int d=di[i];aH[d]=max(aH[d],b[i].h);aL[d]=min(aL[d],b[i].l);aN[d]++;}}
  vector<double>rH(n),rL(n);{double h=-1e9,l=1e9;int d=-1;for(long i=0;i<n;i++){if(di[i]!=d){d=di[i];h=-1e9;l=1e9;}rH[i]=h;rL[i]=l;h=max(h,b[i].h);l=min(l,b[i].l);}} // truoc nen i
  vector<Bar>x;{long key=-1;for(long i=0;i<n;i++){long k=(long)b[i].sid*2000+rel(b[i].mod)/tf;if(k!=key){x.push_back({b[i].o,b[i].h,b[i].l,b[i].c,i,i});key=k;}else{Bar&z=x.back();z.h=max(z.h,b[i].h);z.l=min(z.l,b[i].l);z.c=b[i].c;z.e=i;}}}
  int N=x.size();
  for(int s=1;s>=-1;s-=2){
    auto O=[&](long i){return s*b[i].o;};auto H=[&](long i){return s>0?b[i].h:-b[i].l;};auto L=[&](long i){return s>0?b[i].l:-b[i].h;};
    auto XH=[&](int j){return s>0?x[j].h:-x[j].l;};auto XL=[&](int j){return s>0?x[j].l:-x[j].h;};auto XC=[&](int j){return s*x[j].c;};
    int lastd=-1;
    auto emit=[&](long fi,double en,double sl,bool lim,int typ,int swp){ if(fi>=n)return false;int r0=rel(b[fi].mod),d=di[fi];if(d==lastd||r0<T0||r0>=T1||adr[d]<=0)return false;
      double px=fabs(en),sp=px*bp/1e4,ep=en+sp+px*slip/1e4,R=ep-sl;if(R<mr*adr[d]||R<=0)return false;lastd=d;
      double mf=0,res=0;bool arm=0;long y=fi;for(;;y++){if(y>=n||b[y].sid!=b[fi].sid||rel(b[y].mod)>=flat){res=((y<n?O(y):s*b[n-1].c)-ep)/R;break;}
        if(L(y)<=sl){res=((y==fi?sl:min(sl,O(y)))-ep)/R;if(!arm)break;}
        if(arm){double q=ep+.05*R;if(L(y)<=q){res=(min(q,O(y))-ep)/R;break;}}
        if(y>fi||!lim)mf=max(mf,(H(y)-ep)/R);if(be>0&&mf>=be)arm=1;}
      fprintf(o,"%lld,%lld,%d,%d,%d,%.4f,%.5f,%.4f,%d,%d,%.4f,%.3f,%.4f\n",b[fi].t,b[min(y,n-1)].t,b[fi].sid,b[fi].mod,s,s*ep,R,R/adr[d],typ,swp,res,mf,s*sl);return true;};
    double SH=1e18,SL=-1e18;int iH=-1,iL=-1;bool ch=1,cl=1;int tr=0;struct P{double lv,org;int j0;};vector<P>pd;
    for(int j=2*sw+1;j<N-1;j++){
      if(st==1)for(long i=x[j].a;i<=x[j].e;i++){double lo=L(i);for(size_t k=0;k<pd.size();k++)if(lo<=pd[k].lv){double lv=min(pd[k].lv,O(i));int d=di[i];if(ph[d]>0&&(s>0?lv<pl[d]:-lv>ph[d]))emit(i,lv,pd[k].org,1,1,0);pd.erase(pd.begin()+k);k--;}}
      for(size_t k=0;k<pd.size();k++)if(j-pd[k].j0>=wait||XL(j)<pd[k].org){pd.erase(pd.begin()+k);k--;}
      long fi=x[j+1].a;
      if(st==3&&iL>=0&&!cl&&XL(j)<SL&&XC(j)>SL){int d=di[fi];double p=b[fi].o;if(ph[d]>0&&(s>0?p>ph[d]:p<pl[d]))emit(fi,O(fi),XL(j),0,0,1);}
      if(!ch&&XC(j)>SH){int typ=tr<0;tr=1;ch=1;int k=iH;for(int q=iH;q<j;q++)if(XL(q)<XL(k))k=q;double org=XL(k);
        if(st==1&&typ){for(int q=j;q>=k+2;q--)if(XL(q)>XH(q-2)){pd.push_back({XL(q),org,j});break;}}
        if(st==2){int d=di[fi];bool hb=rH[fi]>aH[d],lb=rL[fi]<aL[d];if(aN[d]>=168&&rel(b[fi].mod)>=360&&(s>0?hb&&!lb:lb&&!hb))emit(fi,O(fi),org,0,typ,0);}}
      if(!cl&&XC(j)<SL){cl=1;tr=-1;pd.clear();}
      int p=j-sw;bool P1=1,P2=1;for(int q=p-sw;q<=p+sw;q++)if(q!=p){if(XH(q)>=XH(p)&&(q<p||XH(q)>XH(p)))P1=0;if(XL(q)<=XL(p)&&(q<p||XL(q)<XL(p)))P2=0;}
      if(P1){SH=XH(p);iH=p;ch=0;}if(P2){SL=XL(p);iL=p;cl=0;}
    }
  }
  fclose(o);}

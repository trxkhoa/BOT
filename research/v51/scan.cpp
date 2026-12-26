// Quet nhieu cach vao lenh trong ngay tren mot cap: mode 0 nen M5 dong ngoai vung, 1 cham la vao, 2 theo nen dau, 3 nguoc nen dau, 4 pha gia (quet roi dong lai vao trong)
#include <cstdio>
#include <ctime>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <algorithm>
using namespace std;struct B{long long t;double o,h,l,c;int sid;short mod,dow;};
static inline int rel(int m){return (m-1020+1440)%1440;}  // ngay bat dau 17:00 NY
int main(int c,char**v){ // scan file.bin out.csv bp slip
  FILE*f=fopen(v[1],"rb");fseek(f,0,SEEK_END);long n=ftell(f)/48;rewind(f);vector<B>b(n);if(fread(b.data(),48,n,f)!=(size_t)n)return 1;fclose(f);double bp=atof(v[3]),slip=atof(v[4]);
  vector<short>R(n);for(long i=0;i<n;i++)R[i]=rel(b[i].mod);
  // ngay = sid (18:00) ; gio 17-18 thuoc ngay truoc, bo qua
  vector<long>ds;for(long i=0;i<n;i++)if(!i||b[i].sid!=b[i-1].sid)ds.push_back(i);ds.push_back(n);int D=ds.size()-1;
  vector<double>atr(D,0);{vector<double>tr;for(int d=0;d<D;d++){int q=min<int>(tr.size(),14);if(q>=5){double s=0;for(int i=0;i<q;i++)s+=tr[tr.size()-1-i];atr[d]=s/q;}long a=ds[d],e=ds[d+1];if(e-a<300)continue;double h=-1e18,l=1e18;for(long i=a;i<e;i++){h=max(h,b[i].h);l=min(l,b[i].l);}tr.push_back(h-l);}}
  vector<int>yr(D);for(int d=0;d<D;d++){time_t t=b[ds[d]].t+43200;struct tm g;gmtime_r(&t,&g);yr[d]=g.tm_year+1900;}
  // chi so phut -> vi tri trong ngay
  vector<int>pos((size_t)D*1441,-1);for(int d=0;d<D;d++){long p=ds[d];for(int m=0;m<=1440;m++){while(p<ds[d+1]&&((R[p]-60+1440)%1440)<m)p++;pos[(size_t)d*1441+m]=p-ds[d];}}
  auto at=[&](int d,int mod){int m=(mod-1080+1440)%1440;return ds[d]+pos[(size_t)d*1441+m];};
  int W[][2]={{1080,1200},{1080,1260},{1080,1320},{1080,0},{1140,1200},{1140,1320},{1200,1260},{1200,1320},{1200,0},{1200,120},{1260,0},{1320,120},{0,60},{0,120},{0,180},{60,120},{60,180},{120,150},{120,180},{120,240},{180,195},{180,210},{180,240},{180,300},{180,480},{240,300},{300,420},{300,480},{420,480},{420,510},{480,495},{480,510},{480,540},{510,540},{510,570},{540,600},{570,585},{570,600},{600,615},{600,660},{660,720}};
  int nW=sizeof(W)/sizeof(W[0]);int FL[]={600,720,955,1015};
  FILE*o=fopen(v[2],"w");fprintf(o,"r0,r1,mode,sl,flat,per,n,mt,st,m2,s2\n");
  for(int w=0;w<nW;w++){int r0=W[w][0],r1=W[w][1];int q1=(r1-1080+1440)%1440;
   for(int mode=0;mode<5;mode++)for(int sl=0;sl<3;sl++){if((mode==2||mode==3)&&sl==1)continue;if(mode==4&&sl>0)continue;
    for(int fi_=0;fi_<4;fi_++){int flat=FL[fi_];int qf=(flat-1080+1440)%1440;if(qf-q1<90)continue;int ql=min(q1+300,qf-60);
     double S[4][5]={{0}};
     for(int d=0;d<D;d++){if(atr[d]<=0||ds[d+1]-ds[d]<300)continue;long a=at(d,r0),e1=at(d,r1),eF=at(d,flat),eL=ds[d]+pos[(size_t)d*1441+ql],E=ds[d+1];if(eF>=E)eF=E-1;
      int len=(r1-r0+1440)%1440;if(e1-a<len*0.7||e1>=eF)continue;double H=-1e18,L=1e18;for(long i=a;i<e1;i++){H=max(H,b[i].h);L=min(L,b[i].l);}if(!(H>L))continue;
      int dir=0;long fi=-1;double en=0,ext=0;
      if(mode==2||mode==3){double C=b[e1-1].c,O=b[a].o;if(C==O)continue;dir=C>O?1:-1;if(mode==3)dir=-dir;fi=e1;en=b[e1].o;}
      else if(mode==1){for(long x=e1;x<eL;x++){bool u=b[x].h>H,z=b[x].l<L;if(u&&z)break;if(u){dir=1;fi=x;en=max(H,b[x].o);break;}if(z){dir=-1;fi=x;en=min(L,b[x].o);break;}}}
      else if(mode==0){for(long x=e1;x<eL&&x+1<E;x++){if(b[x+1].mod/5==b[x].mod/5)continue;if(b[x].c>H)dir=1;else if(b[x].c<L)dir=-1;if(dir){fi=x+1;en=b[fi].o;break;}}}
      else {double hi=-1e18,lo=1e18;bool su=0,sd=0;for(long x=e1;x<eL&&x+1<E;x++){if(b[x].h>H){su=1;hi=max(hi,b[x].h);}if(b[x].l<L){sd=1;lo=min(lo,b[x].l);}if(su&&sd)break;if(b[x+1].mod/5==b[x].mod/5)continue;if(su){hi=max(hi,b[x].h);if(b[x].c<H){dir=-1;ext=hi;}}if(sd){if(b[x].c>L){dir=1;ext=lo;}}if(dir){fi=x+1;en=b[fi].o;break;}}}
      if(!dir||fi<0||fi>=eF)continue;
      double sp=en*bp/1e4,ep=en+(dir>0?sp:0)+dir*en*slip/1e4,sL;
      if(mode==4)sL=dir>0?ext:ext+sp;else if(sl==0)sL=dir>0?L:H+sp;else if(sl==1)sL=(H+L)/2+(dir>0?0:sp);else sL=ep-dir*.25*atr[d];
      double r=dir*(ep-sL);if(r<=en*2e-4)continue;  // SL duoi 2 phan van: bo
      double rt=0,r2=0;bool d2=0,done=0;
      for(long y=fi;y<=eF;y++){double add=dir>0?0:sp;double op=b[y].o+add;if(y==eF){rt=dir*(op-ep)/r;done=1;if(!d2)r2=rt;break;}
        double hi=b[y].h+add,lo=b[y].l+add;bool hs=dir>0?lo<=sL:hi>=sL;
        if(hs){double px=y==fi?sL:(dir>0?min(sL,op):max(sL,op));rt=dir*(px-ep)/r-en*slip/1e4/r*0;done=1;if(!d2)r2=rt;break;}
        if(!d2&&!(y==fi&&mode==1)){double g=dir>0?(hi-ep)/r:(ep-lo)/r;if(g>=2){r2=2;d2=1;}}}
      if(!done)continue;int p=yr[d]<2010?0:yr[d]<2019?1:yr[d]<2023?2:3;S[p][0]++;S[p][1]+=rt;S[p][2]+=rt*rt;S[p][3]+=r2;S[p][4]+=r2*r2;}
     for(int p=0;p<4;p++)if(S[p][0]>20){double N=S[p][0];fprintf(o,"%d,%d,%d,%d,%d,%d,%d,%.5f,%.5f,%.5f,%.5f\n",r0,r1,mode,sl,flat,p,(int)N,S[p][1]/N,sqrt(max(1e-9,S[p][2]/N-pow(S[p][1]/N,2))),S[p][3]/N,sqrt(max(1e-9,S[p][4]/N-pow(S[p][3]/N,2))));}
    }}}
  fclose(o);}

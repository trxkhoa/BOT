// CRT (nen khung lon C1 -> C2 quet mot phia -> dong lai trong vung), vao: 0=cho C2 dong; 1=TBS khung nho trong C2; 2=TWS khung nho; 3=TBS hoac TWS. Kem dac trung hap thu (ABS).
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <string>
#include <map>
#include <algorithm>
using namespace std;struct B{long long t;double o,h,l,c;int sid;short mod,dow;};
map<string,string> A;double P(const char*k,double d){auto i=A.find(k);return i==A.end()?d:atof(i->second.c_str());}
int main(int c,char**v){for(int i=2;i<c;i++){string s=v[i];size_t e=s.find('=');A[s.substr(0,e)]=s.substr(e+1);}
 FILE*f=fopen(v[1],"rb");fseek(f,0,SEEK_END);long n=ftell(f)/48;rewind(f);vector<B>b(n);if(fread(b.data(),48,n,f)!=(size_t)n)return 1;fclose(f);
 vector<float>V(n,0);string vf=v[1];vf=vf.substr(0,vf.size()-4)+".v";f=fopen(vf.c_str(),"rb");bool hv=f!=0;if(f){if(fread(V.data(),4,n,f)!=(size_t)n)return 2;fclose(f);}
 int H=P("H",240),off=P("off",1020),tf=P("tf",15),mode=P("mode",0),flat=P("flat",955),kb=P("kb",3);double bp=P("bp",.5),slip=P("slip",.5);
 auto rel=[&](int m){return (m-off+1440)%1440;};
 // day key theo gio bat dau off (NY) : dung t cua nen dau -> gom theo khoi lien tuc
 struct C{long a,e;double o,h,l,c;long long day;int k;};vector<C>h;
 long long dk=-1;int pk=-1;
 for(long i=0;i<n;i++){int r=rel(b[i].mod);long long day=(b[i].t/60-r)/1440;/*xap xi*/int k=r/H;if(h.empty()||k!=pk||llabs(day-dk)>0){h.push_back({i,i+1,b[i].o,b[i].h,b[i].l,b[i].c,day,k});pk=k;dk=day;}else{C&x=h.back();x.e=i+1;x.h=max(x.h,b[i].h);x.l=min(x.l,b[i].l);x.c=b[i].c;}}
 // ATR ngay
 map<int,pair<double,double>>dr;for(auto&x:b){auto it=dr.find(x.sid);if(it==dr.end())dr[x.sid]={x.h,x.l};else{it->second.first=max(it->second.first,x.h);it->second.second=min(it->second.second,x.l);}}
 map<int,double>atr,pdh,pdl;{vector<double>q;double ph=0,pl=0;for(auto&z:dr){double s=0;int m=min<int>(14,q.size());for(int i=0;i<m;i++)s+=q[q.size()-1-i];atr[z.first]=m>=10?s/m:0;pdh[z.first]=ph;pdl[z.first]=pl;ph=z.second.first;pl=z.second.second;q.push_back(ph-pl);}}
 // nen khung nho
 struct L{long a,e;double o,h,l,c,v,d,pth;};vector<L>s;vector<long>li(n);
 {long long ps=-1;for(long i=0;i<n;i++){long long q=b[i].t/(tf*60);if(q!=ps){s.push_back({i,i+1,b[i].o,b[i].h,b[i].l,b[i].c,0,0,0});ps=q;}L&x=s.back();x.e=i+1;x.h=max(x.h,b[i].h);x.l=min(x.l,b[i].l);x.c=b[i].c;double sg=b[i].c>b[i].o?1:b[i].c<b[i].o?-1:0;x.v+=V[i];x.d+=sg*V[i];x.pth+=b[i].h-b[i].l;li[i]=s.size()-1;}}
 vector<double>va(s.size(),0),pa(s.size(),0);{double sv=0,sp=0;for(size_t i=0;i<s.size();i++){if(i>=20){va[i]=sv/20;pa[i]=sp/20;}sv+=s[i].v;sp+=s[i].pth;if(i>=20){sv-=s[i-20].v;sp-=s[i-20].pth;}}}
 FILE*o=fopen(A["out"].c_str(),"w");fprintf(o,"t,te,sid,mod,dow,dir,entry,risk,k,r1,r2,r3,rt,rmid,ropp,ropp3,rr,rngA,dep,vr,dl,cp,pr,nb,body,c1d,pdx,sw\n");
 for(size_t j=1;j+1<h.size();j++){C&c1=h[j-1],&c2=h[j];if(c2.a-c1.a>H*3||c1.e-c1.a<H/2/max(1,(int)((b[1].t-b[0].t)/60))||c1.h<=c1.l)continue;
  int dir=0;long fi=-1;double ext=0;int sl0=-1,sl1=-1;int sw=0;
  if(mode==0){bool u=c2.h>c1.h,d=c2.l<c1.l;if(u==d||!(c2.c<c1.h&&c2.c>c1.l))continue;dir=d?1:-1;fi=c2.e;ext=d?c2.l:c2.h;
    // nen khung nho chua cuc tri
    for(long i=c2.a;i<c2.e;i++)if((d?b[i].l:b[i].h)==ext){sl0=sl1=li[i];break;}
    sw=2;
  }else{
    bool tu=false,td=false;double eu=-1e18,ed=1e18;int bu=-1,bd=-1;// chi so nen dong ngoai gan nhat
    for(size_t q=li[c2.a];q<s.size()&&s[q].a<c2.e;q++){L&x=s[q];if(x.a<c2.a)continue;
      if(x.h>c1.h)tu=true;if(x.l<c1.l)td=true;if(tu&&td)break;if(tu)eu=max(eu,x.h);if(td)ed=min(ed,x.l);
      bool sig=false;
      if(td&&x.c>c1.l&&x.c<c1.h){ if(bd>=0&&(int)q-bd<=kb&&(mode&1)){sig=true;sw=1;sl0=bd;} else if(bd<0&&x.l<c1.l&&(mode&2)){sig=true;sw=2;sl0=q;} if(sig){dir=1;ext=ed;} }
      if(tu&&x.c<c1.h&&x.c>c1.l){ if(bu>=0&&(int)q-bu<=kb&&(mode&1)){sig=true;sw=1;sl0=bu;} else if(bu<0&&x.h>c1.h&&(mode&2)){sig=true;sw=2;sl0=q;} if(sig){dir=-1;ext=eu;} }
      if(sig){sl1=q;fi=x.e;break;}
      if(x.c<c1.l)bd=q;if(x.c>c1.h)bu=q;
    }
  }
  if(!dir||fi<0||fi>=n||b[fi].t-b[fi-1].t>3600*3)continue;
  int m=b[fi].mod;if(m>=flat&&m<1080&&flat<1080)continue;if(m>=flat-10&&m<flat)continue;
  double en=b[fi].o,sp=en*bp/1e4,sx=en*slip/1e4,ep=en+(dir>0?sp:0)+dir*sx;double sl=dir>0?ext:ext+sp;double R=dir*(ep-sl);int sd=b[fi].sid;double at=atr[sd];if(R<=0||at<=0)continue;
  double mid=(c1.h+c1.l)/2,opp=dir>0?c1.h:c1.l;double tg[5]={ep+dir*R,ep+dir*2*R,ep+dir*3*R,mid,opp};double rs[5];bool dn[5]={0};for(int z=3;z<5;z++)if(dir*(tg[z]-ep)<=0){dn[z]=1;rs[z]=NAN;}
  double rt=0,r3=NAN;bool d3=0;long xe=fi;long c3e=h[j+1].e; if(mode)c3e=max(c3e,c2.e);
  for(long y=fi;y<n;y++){double ad=dir>0?0:sp,hi=b[y].h+ad,lo=b[y].l+ad,op=b[y].o+ad;bool end=(b[y].mod>=flat&&b[y].mod<1080)||b[y].sid!=sd;bool hs=dir>0?lo<=sl:hi>=sl;
    if(!d3&&y>=c3e){r3=dir*(op-ep)/R;d3=1;}
    if(end){double rv=dir*(op-ep)/R;for(int z=0;z<5;z++)if(!dn[z]){rs[z]=rv;dn[z]=1;}rt=rv;if(!d3){r3=rv;d3=1;}xe=y;break;}
    if(hs){double px=y==fi?sl:(dir>0?min(sl,op):max(sl,op));px-=dir*sx;double rv=dir*(px-ep)/R;for(int z=0;z<5;z++)if(!dn[z]){rs[z]=rv;dn[z]=1;}rt=rv;if(!d3){r3=rv;d3=1;}xe=y;break;}
    for(int z=0;z<5;z++)if(!dn[z]&&(dir>0?hi>=tg[z]:lo<=tg[z])){rs[z]=dir*(tg[z]-ep)/R;dn[z]=1;if(z==4&&!d3){r3=rs[4];d3=1;}}
    if(y==n-1){double rv=dir*(b[y].c-ep)/R;for(int z=0;z<5;z++)if(!dn[z]){rs[z]=rv;dn[z]=1;}rt=rv;if(!d3)r3=rv;xe=y;}
  }
  // hap thu tren cac nen quet sl0..sl1
  double vv=0,dd=0,pp=0,vmx=0,pmx=0;for(int q=sl0;q<=sl1;q++){vv+=s[q].v;dd+=s[q].d;if(va[q]>0)vmx=max(vmx,s[q].v/va[q]);if(pa[q]>0)pmx=max(pmx,s[q].pth/pa[q]);}
  L&w=s[sl1];double cp=w.h>w.l?(dir>0?(w.c-w.l):(w.h-w.c))/(w.h-w.l):.5;double c1r=c1.h-c1.l;
  fprintf(o,"%lld,%lld,%d,%d,%d,%d,%.4f,%.5f,%d,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.2f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%d,%.3f,%d,%d,%d\n",b[fi].t,b[xe].t,sd,m,b[fi].dow,dir,ep,R,c2.k,rs[0],rs[1],rs[2],rt,rs[3],rs[4],r3,dir*(opp-ep)/R,c1r/at,(dir>0?c1.l-ext:ext-c1.h)/c1r,vmx,vv>0?dir*dd/vv:0,cp,pmx,sl1-sl0+1,dir*(w.c-w.o)/(w.h-w.l+1e-9),(c1.c>c1.o?1:-1)*dir,(dir>0?ext<=pdl[sd]:ext>=pdh[sd])?1:0,sw);
 }
 fclose(o);}

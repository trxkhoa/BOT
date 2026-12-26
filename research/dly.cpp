// Cac kieu vao lenh 1 lan/ngay: breakout khoang mo cua, theo chieu nen dau, dao chieu. Trong 1 phut: SL truoc TP.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <string>
#include <map>
#include <algorithm>
using namespace std;struct B{long long t;double o,h,l,c;int sid;short mod,dow;};
map<string,string> A;double P(const char*k,double d){auto i=A.find(k);return i==A.end()?d:atof(i->second.c_str());}
static inline int rel(int m){return (m-1080+1440)%1440;}
int main(int c,char**v){
  for(int i=2;i<c;i++){string s=v[i];size_t e=s.find('=');A[s.substr(0,e)]=s.substr(e+1);}
  FILE*f=fopen(v[1],"rb");fseek(f,0,SEEK_END);long n=ftell(f)/48;rewind(f);vector<B>b(n);if(fread(b.data(),48,n,f)!=(size_t)n)return 1;fclose(f);
  int r0=rel(P("r0",570)),r1=rel(P("r1",585)),last=rel(P("last",945)),flat=rel(P("flat",955)),mode=P("mode",0),k=P("k",5),slm=P("sl",0),mx=P("max",1);double bp=P("bp",.5),fa=P("fa",.2),minr=P("minr",0),slip=P("slip",0);
  vector<long>ds;for(long i=0;i<n;i++)if(!i||b[i].sid!=b[i-1].sid)ds.push_back(i);ds.push_back(n);
  FILE*o=fopen(A["out"].c_str(),"w");fprintf(o,"t,te,sid,mod,dow,dir,entry,risk,r1,r2,r3,r5,rt,mfe,mae,rng,atr,pdc,pdh,pdl,op,nth\n");
  vector<double> tr;double pc=0,ph=0,pl=0;
  for(size_t d=0;d+1<ds.size();d++){long a=ds[d],e=ds[d+1];if(e-a<300)continue;
    double atr=0;int q=min<int>(tr.size(),14);for(int i=0;i<q;i++)atr+=tr[tr.size()-1-i];if(q)atr/=q;
    double H=-1e18,L=1e18,O=0,C=0;long i1=-1;int cnt=0;double dH=-1e18,dL=1e18,cl=0;
    for(long i=a;i<e;i++){int r=rel(b[i].mod);dH=max(dH,b[i].h);dL=min(dL,b[i].l);if(b[i].mod<960&&b[i].mod>=570)cl=b[i].c;if(r>=r0&&r<r1){if(!cnt)O=b[i].o;H=max(H,b[i].h);L=min(L,b[i].l);C=b[i].c;cnt++;}if(r>=r1&&i1<0)i1=i;}
    if(atr>0&&cnt>=(r1-r0)*0.7&&i1>0&&rel(b[i1].mod)<r1+10&&H>L){
      long x=i1;int nth=0;
      while(nth<mx&&x<e){
        // tim tin hieu
        int dir=0;long fi=-1;double en=0;
        if(mode==2||mode==3){ if(nth)break; if(C==O)break;dir=C>O?1:-1;if(mode==3)dir=-dir;fi=x;en=b[x].o; }
        else if(mode==0){ // nen k phut dong ngoai
          for(;x<e;x++){int r=rel(b[x].mod);if(r>=last)break;bool endk=(x+1==e)||((rel(b[x+1].mod))/k!=r/k);if(!endk||x+1>=e)continue;if(b[x].c>H)dir=1;else if(b[x].c<L)dir=-1;if(dir){fi=x+1;if(rel(b[fi].mod)>=flat)fi=-1;else en=b[fi].o;break;}}
        } else { for(;x<e;x++){int r=rel(b[x].mod);if(r>=last)break;bool u=b[x].h>H,w=b[x].l<L;if(u&&w)break;if(u){dir=1;fi=x;en=max(H,b[x].o);break;}if(w){dir=-1;fi=x;en=min(L,b[x].o);break;}} }
        if(fi<0||!dir)break;
        double sp=en*bp/1e4,ep=en+(dir>0?sp:0)+dir*en*slip/1e4;
        double sl=slm==0?(dir>0?L:H+sp):slm==1?(H+L)/2+(dir>0?0:sp):ep-dir*fa*atr;
        double R=dir*(ep-sl);if(R<=0||R<minr*atr){break;}
        double tR[4]={1,2,3,5},rs[4];bool dn[4]={0};double rt=0,mfe=0,mae=0;long xe=fi;
        for(long y=fi;y<e;y++){int r=rel(b[y].mod);bool end=r>=flat||y+1==e;double add=dir>0?0:sp;double hi=b[y].h+add,lo=b[y].l+add,op=b[y].o+add;
          bool hs=dir>0?lo<=sl:hi>=sl; if(y==fi&&mode==1)hs=dir>0?lo<=sl:hi>=sl;
          if(end&&!hs){double rv=dir*(op-ep)/R;for(int z=0;z<4;z++)if(!dn[z]){rs[z]=rv;dn[z]=1;}rt=rv;xe=y;break;}
          if(hs){double px=(y==fi)?sl:(dir>0?min(sl,op):max(sl,op));double rv=dir*(px-ep)/R;for(int z=0;z<4;z++)if(!dn[z]){rs[z]=rv;dn[z]=1;}rt=rv;mae=min(mae,rv);xe=y;break;}
          double g=dir>0?(hi-ep)/R:(ep-lo)/R,ad=dir>0?(lo-ep)/R:(ep-hi)/R;mae=min(mae,ad);
          if(!(y==fi&&mode==1)){mfe=max(mfe,g);for(int z=0;z<4;z++)if(!dn[z]&&g>=tR[z]){rs[z]=tR[z];dn[z]=1;}}
        }
        nth++;fprintf(o,"%lld,%lld,%d,%d,%d,%d,%.4f,%.5f,%.3f,%.3f,%.3f,%.3f,%.3f,%.2f,%.2f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%d\n",b[fi].t,b[xe].t,b[a].sid,b[fi].mod,b[a].dow,dir,ep,R,rs[0],rs[1],rs[2],rs[3],rt,mfe,mae,(H-L)/atr,atr,pc,ph,pl,O,nth);
        x=xe+1;
      }
    }
    tr.push_back(dH-dL);if(cl)pc=cl;ph=dH;pl=dL;
  }
  fclose(o);
}

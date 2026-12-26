// Vung nhieu (Zarattini): bien = max/min(open,prev close)*(1+-sigma(m)); kiem tra moi step phut; thoat khi dong ve trong bien/TWAP hoac SL cung fa*ATR hoac flat
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <string>
#include <map>
#include <algorithm>
#include <deque>
using namespace std;struct B{long long t;double o,h,l,c;int sid;short mod,dow;};
map<string,string> A;double P(const char*k,double d){auto i=A.find(k);return i==A.end()?d:atof(i->second.c_str());}
int main(int c,char**v){for(int i=2;i<c;i++){string s=v[i];size_t e=s.find('=');A[s.substr(0,e)]=s.substr(e+1);}
  FILE*f=fopen(v[1],"rb");fseek(f,0,SEEK_END);long n=ftell(f)/48;rewind(f);vector<B>b(n);if(fread(b.data(),48,n,f)!=(size_t)n)return 1;fclose(f);
  double bp=P("bp",.5),fa=P("fa",.3),vm=P("vm",1),slip=P("slip",0);int step=P("step",30),mx=P("max",1),trail=P("trail",1),flat=P("flat",955),st0=P("st",600);
  vector<deque<double>> H(390);vector<long>ds;for(long i=0;i<n;i++)if(!i||b[i].sid!=b[i-1].sid)ds.push_back(i);ds.push_back(n);
  FILE*o=fopen(A["out"].c_str(),"w");fprintf(o,"t,te,sid,mod,dow,dir,entry,risk,r2,rt,nth\n");vector<double>tr;double pc=0;
  for(size_t d=0;d+1<ds.size();d++){long a=ds[d],e=ds[d+1];if(e-a<300)continue;vector<long>ix(391,-1);double dH=-1e18,dL=1e18;for(long i=a;i<e;i++){dH=max(dH,b[i].h);dL=min(dL,b[i].l);int m=b[i].mod-570;if(m>=0&&m<390)ix[m]=i;}
    if(ix[0]<0)continue;double op=b[ix[0]].o;double atr=0;int q=min<int>(tr.size(),14);for(int i=0;i<q;i++)atr+=tr[tr.size()-1-i];if(q)atr/=q;
    if(q==14&&pc>0&&H[60].size()>=14){double up=max(op,pc),dn=min(op,pc);double tw=0;int tn=0;int pos=0,nth=0;double ep=0,sl=0,R=0,r2=0;bool d2=0;long fi=0;
      auto close=[&](long y,double px){double rv=pos*(px-ep)/R;if(!d2)r2=rv;nth++;fprintf(o,"%lld,%lld,%d,%d,%d,%d,%.4f,%.5f,%.3f,%.3f,%d\n",b[fi].t,b[y].t,b[a].sid,b[fi].mod,b[a].dow,pos,ep,R,r2,rv,nth);pos=0;};
      for(int m=0;m<390;m++){long i=ix[m];if(i<0)continue;int mod=570+m;double sp=b[i].c*bp/1e4,ad=pos>0?0:sp;
        if(pos){if(mod>=flat){close(i,b[i].o+ad);break;}
          double hi=b[i].h+ad,lo=b[i].l+ad,oo=b[i].o+ad;if(pos>0?lo<=sl:hi>=sl){close(i,i==fi?sl:(pos>0?min(sl,oo):max(sl,oo)));}
          else if(!d2&&(pos>0?hi-ep:ep-lo)>=2*R){r2=2;d2=1;}}
        tw+=(b[i].h+b[i].l+b[i].c)/3;tn++;
        if((mod+1)%step==0&&mod+1>=st0&&mod+1<flat-10&&m<389&&ix[m+1]>0&&H[m].size()>=14){double s=0;for(double x:H[m])s+=x;s/=H[m].size();double U=up*(1+vm*s),L=dn*(1-vm*s),T=tw/tn,cl=b[i].c;long y=ix[m+1];
          if(pos&&trail){double k=pos>0?max(U,T):min(L,T);if(pos>0?cl<k:cl>k)close(y,b[y].o+ad);}
          if(!pos&&nth<mx){int dir=cl>max(U,trail?T:U)?1:cl<min(L,trail?T:L)?-1:0;if(P("gapd",0)&&dir*(op-pc)<=0)dir=0;if(dir){pos=dir;double s1=b[y].o*bp/1e4;ep=b[y].o+(dir>0?s1:0)+dir*b[y].o*slip/1e4;R=fa*atr;sl=ep-dir*R;fi=y;d2=0;}}}
      }
      if(pos){long y=ix[389]>0?ix[389]:e-1;close(y,b[y].c);}
    }
    for(int m=0;m<390;m++)if(ix[m]>0){H[m].push_back(fabs(b[ix[m]].c/op-1));if(H[m].size()>14)H[m].pop_front();}
    for(int m=389;m>=0;m--)if(ix[m]>0){pc=b[ix[m]].c;break;}
    tr.push_back(dH-dL);
  }fclose(o);}

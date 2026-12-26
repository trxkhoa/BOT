// Kiem thu mo hinh ICT: quet thanh khoan -> MSS (displacement) -> FVG -> limit. Moi tin hieu danh gia doc lap, trong bar: SL truoc TP.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <vector>
#include <string>
#include <map>
#include <algorithm>
using namespace std;
struct B{long long t;double o,h,l,c;int sid;short mod,dow;};
static_assert(sizeof(B)==48,"");
map<string,string> A;
double P(const char*k,double d){auto i=A.find(k);return i==A.end()?d:atof(i->second.c_str());}
struct Lv{double p;int type;bool taken;};   // p trong he truc da lat (luon la buy-side phia tren)
enum{PDH=0,PWH,ASIA,LON,PRE,SW15,AMH,LUNCH,NT};
static inline int rel(int mod){return (mod-1080+1440)%1440;} // phut ke tu 18:00
int main(int c,char**v){
  for(int i=2;i<c;i++){string s=v[i];size_t e=s.find('=');A[s.substr(0,e)]=s.substr(e+1);}
  FILE*f=fopen(v[1],"rb");fseek(f,0,SEEK_END);long n=ftell(f)/48;rewind(f);vector<B> b(n);if(fread(b.data(),48,n,f)!=(size_t)n)return 1;fclose(f);
  int tf=P("tf",1);double bp=P("bp",1);int ws=rel((int)P("ws",510)),we=rel((int)P("we",660)),cancel=rel((int)P("cancel",690)),flat=rel((int)P("flat",955));
  int raidReq=P("raid",1),mssReq=P("mss",1),prem=P("prem",1),slm=P("sl",0),ent=P("ent",0),maxage=P("age",120),pick=P("pick",1);double mingap=P("mingap",0.0),minrisk=P("minrisk",0.0);
  int mask=P("mask",255);int one=P("one",0);
  FILE*o=fopen(A["out"].c_str(),"w");
  fprintf(o,"t,te,sid,mod,dow,dir,types,entry,risk,rr,r1,r15,r2,r3,rd,rt,mfe,mae,gap,disp,atr,mid,o830,wo,pdh,pdl,pdc,pdo,age,hstar,fillmin,lvl\n");
  // ngay phien
  vector<long> ds;for(long i=0;i<n;i++)if(!i||b[i].sid!=b[i-1].sid)ds.push_back(i);ds.push_back(n);
  int nd=ds.size()-1;
  for(int s=1;s>=-1;s-=2){ // s=1: xet BAN (quet dinh); s=-1: xet MUA tren truc lat
    auto Hh=[&](long i){return s>0?b[i].h:-b[i].l;};auto Ll=[&](long i){return s>0?b[i].l:-b[i].h;};auto Cc=[&](long i){return s*b[i].c;};auto Oo=[&](long i){return s*b[i].o;};
    double pdH=0,pdL=0,pdC=0,pdO=0;bool hp=false;double wkH=-1e18,wkL=1e18,pwH=0,pwL=0,wo=0;bool hw=false;int lastdow=9;vector<double> trs;
    vector<double> carry; // dinh 15p chua bi lay tu phien truoc
    for(int d=0;d<nd;d++){
      long a=ds[d],e=ds[d+1];if(e-a<300){continue;}
      int dow=b[a].dow;
      if(dow<=lastdow&&!(dow==lastdow)){ if(wkH>-1e17){pwH=wkH;pwL=wkL;hw=true;} wkH=-1e18;wkL=1e18;wo=b[a].o;}
      lastdow=dow;
      double atr=0;{int k=min<int>(trs.size(),14);for(int i=0;i<k;i++)atr+=trs[trs.size()-1-i];if(k)atr/=k;}
      vector<Lv> up,dn; // up: buy-side (co the bi quet); dn: sell-side (dich)
      if(hp){up.push_back({pdH,PDH,0});dn.push_back({pdL,PDH,0});}
      if(hw){up.push_back({pwH,PWH,0});dn.push_back({pwL,PWH,0});}
      auto rng=[&](int r0,int r1,double&H,double&L){H=-1e18;L=1e18;for(long i=a;i<e;i++){int r=rel(b[i].mod);if(r>=r1)break;if(r>=r0){H=max(H,Hh(i));L=min(L,Ll(i));}}return H>-1e17;};
      struct Ev{int r;int type;int r0,r1;};vector<Ev> ev={{360,ASIA,120,360},{660,LON,480,660},{870,PRE,780,870},{1080,AMH,870,1080},{1140,LUNCH,1080,1140}};size_t ie=0;
      double mid=0,o830=0;
      // nen tf
      vector<double> H,L,C,O;vector<long> E1,S1; // E1: chi so 1m cuoi
      vector<int> pl; // chi so nen tf la pivot low
      double raidH=-1e18;int raidBar=-1;int raidTypes=0;long raidT=0;double raidLv=0;bool used=false;
      // swing 15m
      vector<double> h15,l15;int cur15=-1;
      int curk=-1;bool done=false;
      for(long i=a;i<e;i++){
        int r=rel(b[i].mod);
        if(!mid&&b[i].mod<1080&&b[i].mod>=0)mid=b[i].o; if(!o830&&r>=870)o830=b[i].o;
        while(ie<ev.size()&&r>=ev[ie].r){double hh,ll;if(rng(ev[ie].r0,ev[ie].r1,hh,ll)){up.push_back({hh,ev[ie].type,0});dn.push_back({ll,ev[ie].type,0});}ie++;}
        // 15m swing
        int k15=r/15;if(k15!=cur15){ if(h15.size()>=3){int m=h15.size();if(h15[m-2]>h15[m-1]&&h15[m-2]>=h15[m-3])up.push_back({h15[m-2],SW15,0});if(l15[m-2]<l15[m-1]&&l15[m-2]<=l15[m-3])dn.push_back({l15[m-2],SW15,0});}
          h15.push_back(-1e18);l15.push_back(1e18);cur15=k15;}
        h15.back()=max(h15.back(),Hh(i));l15.back()=min(l15.back(),Ll(i));
        // nen tf
        int k=r/tf;if(k!=curk){curk=k;H.push_back(-1e18);L.push_back(1e18);C.push_back(0);O.push_back(Oo(i));E1.push_back(i);S1.push_back(i);}
        int j=H.size()-1;H[j]=max(H[j],Hh(i));L[j]=min(L[j],Ll(i));C[j]=Cc(i);E1[j]=i;
        // quet
        int ty=0;double lvp=0;for(auto&q:up)if(!q.taken&&Hh(i)>q.p){q.taken=true;if((mask>>q.type)&1){ty|=1<<q.type;lvp=q.p;}}
        for(auto&q:dn)if(!q.taken&&Ll(i)<q.p)q.taken=true;
        if(ty){ if(raidBar<0||j-raidBar>maxage/tf||used){raidTypes=0;raidH=-1e18;used=false;} raidTypes|=ty;raidT=i;raidLv=lvp; if(Hh(i)>=raidH){raidH=Hh(i);raidBar=j;} }
        else if(raidBar>=0&&!used&&Hh(i)>raidH){raidH=Hh(i);raidBar=j;}
        bool last=(i+1==e)||rel(b[i+1].mod)/tf!=k; if(!last)continue;
        if(j>=2&&L[j-1]<L[j]&&L[j-1]<=L[j-2])pl.push_back(j-1);
        if(j<3||r+1<ws||r+1>=we||done)continue;
        int g=-1;double hstar=0;int kh=0;
        if(raidReq){
          if(raidBar<0||used||j-raidBar>maxage/tf)continue;
          kh=raidBar;hstar=raidH;
        }
        if(!raidReq){ // chi can FVG moi o nen j
          if(!(L[j-2]>H[j]+mingap*atr))continue; g=j;kh=max(0,j-2);hstar=max(H[j-2],H[j-1]);
          if(mssReq){int p=-1;for(int q=(int)pl.size()-1;q>=0;q--)if(pl[q]<j-1){p=pl[q];break;}if(p<0||!(L[j-1]<L[p]||L[j]<L[p]))continue;}
          if(rel(b[S1[j-2]].mod)<ws)continue;
        }else{
          int p=-1;for(int q=(int)pl.size()-1;q>=0;q--)if(pl[q]<kh){p=pl[q];break;}
          int br=-1;if(p>=0)for(int q=kh+0;q<=j;q++)if(L[q]<L[p]&&q>kh-1){br=q;break;}
          if(mssReq&&br<0)continue;
          double lo=1e18;for(int q=kh;q<=j;q++)lo=min(lo,L[q]);
          for(int q=max(kh+1,2);q<=j;q++)if(L[q-2]>H[q]+mingap*atr){ if(q-2<kh-1)continue; if(prem&&H[q]<(hstar+lo)/2)continue; bool ok=true;for(int z=q+1;z<=j;z++)if(H[z]>H[q]){ok=false;break;} if(!ok)continue; g=q;if(pick==0)break;}
          if(g<0)continue;
        }
        used=true;if(one)done=true; // chi 1 lenh cho dau tien moi phien, khop hay khong cung dung
        double gapsz=L[g-2]-H[g];double en=ent==0?H[g]:ent==1?H[g]+gapsz/2:C[j];
        double sl=slm==0?max(H[g-1],H[g]):slm==1?max(max(H[g-1],H[g-2]),H[g]):max(hstar,H[g-1]);if(!raidReq&&slm==2)sl=max(max(H[g-1],H[g-2]),H[g]);
        double sp=fabs(en)*bp/1e4;
        // khop lenh. s>0: ban tai bid>=en; s<0 (mua): ask<=limit => bid<=limit-sp => truc lat H>=en+sp
        double leglo=1e18;for(int q=kh;q<=j;q++)leglo=min(leglo,L[q]);
        long x=i+1;long fi=-1;double tgt0=1e18;
        double risk=(sl-en)+(s>0?sp:0); if(risk<=0)continue; if(risk<minrisk*fabs(en)/100)continue;
        // dich: muc sell-side gan nhat chua bi lay, >=1R
        double tg=-1e18;int tty=-1;for(auto&q:dn)if(!q.taken&&q.p<en-risk){if(q.p>tg){tg=q.p;tty=q.type;}}
        for(;x<e;x++){int rr=rel(b[x].mod);if(rr>=cancel)break;double need=en+(s<0?sp:0);if(ent==2||Hh(x)>=need){fi=x;break;}if(Hh(x)>sl+0)break; if(tg>-1e17&&Ll(x)<=tg)break;}
        if(fi<0)continue;
        double ep=en;if(ent==2){ep=Oo(fi)+(s<0?-sp:0);risk=(sl-ep)+(s>0?sp:0);if(risk<=0)continue;}
        // gap mo cua vuot limit: khop gia tot hon thi giu en (bao thu)
        double tR[4]={1,1.5,2,3},rs[4];bool dn4[4]={0};double rd=0;bool rdD=false;double mfe=0,mae=0;long xe=fi;double rt=0;
        for(long y=fi;y<e;y++){int rr=rel(b[y].mod);
          bool end=rr>=flat||y+1==e;
          double hi=Hh(y)+(s>0?sp:0),lo=Ll(y)+(s>0?sp:0);
          // s>0: dong ban o ask = bid+sp ; s<0: mua dong o bid, truc lat khong cong; entry cua mua o ask da la ep(truc lat: -ask)
          bool hs=hi>=sl+(s>0?sp:0)*0; // SL dat tai sl (gia kich hoat ask voi lenh ban)
          double slx=sl;double riskx=slx-ep; // risk thuc theo muc gia khop
          double R=risk;(void)riskx;
          if(s>0)hs=hi>=sl+sp; // SL dat them spread cho lenh ban
          if(end&&!hs){double px=Oo(y)+(s>0?sp:0);double rv=(ep-px)/R;for(int q=0;q<4;q++)if(!dn4[q]){rs[q]=rv;dn4[q]=1;}if(!rdD){rd=rv;rdD=1;}rt=rv;xe=y;break;}
          if(hs){double px=max(s>0?sl+sp:sl,Oo(y)+(s>0?sp:0));if(y==fi)px=s>0?sl+sp:sl;double rv=(ep-px)/R;for(int q=0;q<4;q++)if(!dn4[q]){rs[q]=rv;dn4[q]=1;}if(!rdD){rd=rv;rdD=1;}rt=rv;mae=min(mae,rv);xe=y;break;}
          mae=min(mae,(ep-hi)/R);
          if(y>fi){mfe=max(mfe,(ep-lo)/R);for(int q=0;q<4;q++)if(!dn4[q]&&lo<=ep-tR[q]*R){rs[q]=tR[q];dn4[q]=1;}
            if(!rdD&&tg>-1e17&&lo<=tg){rd=(ep-tg)/R;rdD=1;}}
        }
        fprintf(o,"%lld,%lld,%d,%d,%d,%d,%d,%.3f,%.4f,%.2f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.2f,%.2f,%.4f,%.4f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%d,%.3f,%d,%d\n",b[fi].t,b[xe].t,b[a].sid,b[fi].mod,dow,-s,raidReq?raidTypes:0,s*ep,risk,tg>-1e17?(ep-tg)/risk:0.0,rs[0],rs[1],rs[2],rs[3],tg>-1e17?rd:rs[2],rt,mfe,mae,atr>0?gapsz/atr:0,atr>0?(hstar-leglo)/atr:0,atr,mid,o830,wo,s>0?pdH:-pdL,s>0?pdL:-pdH,s*pdC,s*pdO,(int)((b[i].t-b[raidReq?raidT:i].t)/60),s*hstar,(int)((b[fi].t-b[i].t)/60),tty);
      }
      double dH=-1e18,dL=1e18;for(long i=a;i<e;i++){dH=max(dH,Hh(i));dL=min(dL,Ll(i));}
      trs.push_back(dH-dL);pdH=dH;pdL=dL;pdC=Cc(e-1);pdO=Oo(a);hp=true;wkH=max(wkH,dH);wkL=min(wkL,dL);
    }
  }
  fclose(o);
}

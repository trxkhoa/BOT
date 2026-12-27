// Mô phỏng thi quỹ nhiều bước rồi rút vốn, nhiều mã chung một tài khoản. Mỗi ngày bắt đầu 17:00 New York.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <map>
#include <string>
#include <algorithm>
using namespace std;
struct T{double tin,tout,dayin,dayout,m,R,mae,u,mn;};
map<string,double>A;double P(const char*k,double d){auto i=A.find(k);return i==A.end()?d:i->second;}
int main(int c,char**v){FILE*f=fopen(v[1],"rb");fseek(f,0,SEEK_END);long n=ftell(f)/sizeof(T);rewind(f);vector<T>t(n);if(fread(t.data(),sizeof(T),n,f)!=(size_t)n)return 1;fclose(f);
  for(int i=3;i<c;i++){string s=v[i];size_t e=s.find('=');A[s.substr(0,e)]=atof(s.c_str()+e+1);}
  double mu0[12]={.078,.040,.066,.052,.070,.105,.058,.059,.050,0.080,0.140,0.120},m20[12]={2.70,1.85,.83,1.72,1.66,1.81,1.06,1.21,1.13,6.20,14.80,16.00},co[12]={1,.8,.9,.7,.8,.9,.9,.6,.5,0.5,0.8,0.6},mm[12]={0},nn[12]={0};for(auto&x:t){mm[(int)x.m]+=x.R;nn[(int)x.m]++;}for(int k=0;k<12;k++)if(nn[k])mm[k]/=nn[k];
  for(int k=0;k<12;k++){mu0[k]=P(("mu"+to_string(k)).c_str(),mu0[k]);m20[k]=P(("mm"+to_string(k)).c_str(),m20[k]);}double edge=P("edge",1);for(auto&x:t)x.R-=mm[(int)x.m]*(1-edge);
  struct E{double t;int k,i;};vector<E>ev;for(int i=0;i<n;i++){ev.push_back({t[i].tin,1,i});ev.push_back({t[i].tout,0,i});}sort(ev.begin(),ev.end(),[](const E&a,const E&b){return a.t<b.t||(a.t==b.t&&(a.k<b.k||(a.k==b.k&&a.i<b.i)));});
  int kelly=P("kelly",1),mask=P("mask",63);double par=P("par",1),cap=P("cap",.5),opn=P("opn",kelly?1.5:0),C0=P("bal",10000),lockp=P("lock",8)/100,maxl=P("maxl",10)/100,dayl=P("dayl",5)/100,dstop=P("dstop",2)/100,mind=P("mind",3),minpay=P("minpay",150),split=P("split",.8);
  int kellyF=P("kellyF",kelly);double parF=P("parF",par),opnF=P("opnF",opn),keep=P("keep",0)/100;int steps=P("steps",2);double tg[3]={P("t1",8)/100,P("t2",5)/100,P("t3",0)/100};double gap=P("gap",2)*86400,gapf=P("gapf",7)*86400,first=P("first",14)*86400,cyc=P("cyc",14)*86400,H=P("H",730)*86400,FH=P("FH",365)*86400;double s0=P("s0",0),s1=P("s1",0),ds=P("ds",7)*86400;
  FILE*o=fopen(v[2],"w");fprintf(o,"start,steps_ok,fail,t_fail,t1,t2,t3,t_fund,t_pay,npay,paid,fund_fail,t_fundfail,ntr,maxrisk,worstday,worsteq\n");
  for(double st=s0;st<=s1;st+=ds){double S[12]={0},Q[12]={0},N[12]={0};int ph=0,fail=0;double tf=-1,tp[3]={-1,-1,-1},tfund=-1,tpay=-1,paid=0,tff=-1;int np=0,ff=0,ntr=0;double B=C0,ps=st,dk=-1,D0=C0,mxr=0,wd=0,we=0;int gd=0;double dayp=0;map<int,double>op;double nextpay=0;
    auto reset=[&](double t0){B=C0;ps=t0;dk=-1;D0=C0;gd=0;dayp=0;op.clear();};
    auto it=lower_bound(ev.begin(),ev.end(),st,[](const E&a,double x){return a.t<x;});
    for(;it!=ev.end();++it){double now=it->t;int i=it->i;auto&x=t[i];int m=x.m;if(!((mask>>m)&1))continue;
      bool fund=ph>=steps;double lim=fund?tfund+FH:st+H;if(now>lim)break;
      double day=it->k?x.dayin:x.dayout;if(day!=dk){if(dayp>=.005*C0)gd++;dk=day;D0=B;dayp=0;}
      int kl=fund?kellyF:kelly;double pr=fund?parF:par,on=fund?opnF:opn;if(it->k==1){if(x.tin<ps)continue;if(B<=C0*(1-lockp)+1e-9)continue;if(B<=D0*(1-dstop))continue;double F=C0*(1-lockp),pct,lm;
        if(kl){double n0=m20[m]/(mu0[m]*mu0[m]),mu=(n0*mu0[m]+S[m])/(n0+N[m]),m2=(n0*m20[m]+Q[m])/(n0+N[m]);double bank=max(0.,(P("grow",0)>0&&!fund)?B-F:min(lockp*B,B-F));pct=min(pr*100*max(0.,mu/m2)*co[m]*bank/B,cap);lm=min(.75,cap*bank/(lockp*B));}
        else{pct=pr;lm=max(.75,pr);}
        if(pct<=0){S[m]+=x.R;Q[m]+=x.R*x.R;N[m]++;continue;}
        double sr=0;for(auto&q:op)sr+=q.second;if(on>0&&sr/B*100+pct>on)continue;
        double lot=floor(B*pct/100/x.u/.01+1e-9)*.01;if(lot<x.mn){if(x.mn*x.u<=B*lm/100)lot=x.mn;else continue;}
        op[i]=lot*x.u;ntr++;mxr=max(mxr,(sr+op[i])/B);
        double w=B;for(auto&q:op)w+=q.second*min(0.,t[q.first].mae);we=min(we,w/C0-1);wd=min(wd,w/D0-1);
        if(w<=C0*(1-maxl)||w<=D0*(1-dayl)){if(fund){ff=1;tff=now-tfund;break;}fail=1;tf=now-st;break;}
      }else{auto q=op.find(i);if(q==op.end())continue;double pl=q->second*x.R;op.erase(q);B+=pl;dayp+=pl;S[m]+=x.R;Q[m]+=x.R*x.R;N[m]++;we=min(we,B/C0-1);wd=min(wd,B/D0-1);
        if(B<=C0*(1-maxl)||B<=D0*(1-dayl)||B<=C0*(1-lockp)+1e-9){if(fund){ff=1;tff=now-tfund;break;}fail=1;tf=now-st;break;}
        if(op.empty()){if(!fund){if(B>=C0*(1+tg[ph])&&gd+(dayp>=.005*C0)>=mind){tp[ph]=now-st;ph++;if(ph>=steps){tfund=now+gapf;reset(tfund);nextpay=tfund+first;}else reset(now+gap);}}
          else if(now>=nextpay&&B-C0*(1+keep)>=minpay){double w=B-C0*(1+keep);paid+=w*split;np++;if(tpay<0)tpay=now-st;B-=w;D0=B;dayp=0;nextpay=now+cyc;}}
      }}
    fprintf(o,"%.0f,%d,%d,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%d,%.2f,%d,%.2f,%d,%.4f,%.4f,%.4f\n",st,ph,fail,tf/86400,tp[0]/86400,tp[1]/86400,tp[2]/86400,tfund>0?(tfund-st)/86400:-1,tpay>0?tpay/86400:-1,np,paid,ff,tff/86400,ntr,mxr,wd,we);}
  fclose(o);}

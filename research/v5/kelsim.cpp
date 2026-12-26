// Khối 20 ngày lấy lại mẫu; cỡ lệnh: kind 0 = % vốn cố định; 1 = Kelly trên phần được lỗ (cushion); 2 = Kelly trên toàn vốn
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <cmath>
#include <algorithm>
#include <random>
using namespace std;
int main(int c,char**v){ // file nmodel ndays kind param cap floorpct years nsim edgescale f1..fk
  FILE*f=fopen(v[1],"rb");int k=atoi(v[2]),n=atoi(v[3]),kind=atoi(v[4]);double p=atof(v[5]),cap=atof(v[6]),L=atof(v[7]);int yr=atoi(v[8]),ns=atoi(v[9]);double es=atof(v[10]);
  vector<double>X(n*k);if(fread(X.data(),8,n*k,f)!=(size_t)n*k)return 1;fclose(f);vector<double>F(k),mu(k,0),q(k,0);for(int j=0;j<k;j++)F[j]=atof(v[11+j]);
  for(int i=0;i<n;i++)for(int j=0;j<k;j++)if(X[i*k+j]>-99){mu[j]+=X[i*k+j];q[j]++;}for(int j=0;j<k;j++)mu[j]/=q[j];
  mt19937_64 g(7);int T=yr*252;vector<double>fin,dd;int hit=0,lock=0,up8=0;
  for(int s=0;s<ns;s++){double E=1,pk=1,mdd=0;bool dead=false,h=false,u=false;for(int t=0;t<T&&!dead;){int st=g()%(n-20);for(int b=0;b<20&&t<T&&!dead;b++,t++){double pl=0;for(int j=0;j<k;j++){double x=X[(st+b)*k+j];if(x<-99)continue;x-=mu[j]*(1-es);double r;if(kind==0)r=p*E;else if(kind==1)r=min(p*F[j]*max(0.,E-(1-L)),cap*E);else r=min(p*F[j]*E,cap*E);pl+=r*x;}
      E+=pl;pk=max(pk,E);mdd=max(mdd,1-E/pk);if(E<=.9&&!u)h=true;if(E>=1.08&&!h)u=true;if(E<=1-L+1e-3)dead=true;}}
    fin.push_back(E);dd.push_back(mdd);hit+=h;lock+=dead;up8+=u;}
  sort(fin.begin(),fin.end());sort(dd.begin(),dd.end());printf("%.4f %.4f %.4f %.4f %.4f %.4f %.4f\n",fin[ns/2],fin[ns/20],dd[ns/2],dd[ns*95/100],hit/(double)ns,lock/(double)ns,up8/(double)ns);}

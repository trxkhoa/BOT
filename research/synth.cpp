// Gia ngau nhien khong troi, giu nguyen lich va do bien dong tung phut (theo bien do nen that), duong di min 60 buoc
#include <cstdio>
#include <cmath>
#include <vector>
#include <random>
#include <algorithm>
using namespace std;struct B{long long t;double o,h,l,c;int sid;short mod,dow;};
int main(int c,char**v){FILE*f=fopen(v[1],"rb");fseek(f,0,SEEK_END);long n=ftell(f)/48;rewind(f);vector<B>b(n);if(!fread(b.data(),48,n,f))return 1;fclose(f);mt19937_64 g(atoi(v[3]));normal_distribution<double>N;
 double p=b[0].o;for(long i=0;i<n;i++){double s=max((b[i].h-b[i].l)/b[i].o,1e-6)/1.6;double o=p,h=p,l=p;for(int k=0;k<60;k++){p*=exp(s/7.746*N(g));h=max(h,p);l=min(l,p);}b[i].o=o;b[i].h=h;b[i].l=l;b[i].c=p;if(p>1e6||p<10)p=1000;}
 f=fopen(v[2],"wb");fwrite(b.data(),48,n,f);fclose(f);}

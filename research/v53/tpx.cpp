// Phát lại từng lệnh trên nến M1 với nhiều SL, cách dời SL và TP
// ./tpx bars.bin trades.bin out.bin nSL nBE nTPabs nTPr nLIQ nLad   (tham số kèm trong trades.bin)
#include <cstdio>
#include <vector>
#include <cmath>
#include <cstdlib>
#include <cstring>
#include <algorithm>
using namespace std;
#pragma pack(push,1)
struct Bar{ long long t; double o,h,l,c; int sid; short mod,dow; };
#pragma pack(pop)
int main(int c,char**v){
  FILE*f=fopen(v[1],"rb"); fseek(f,0,2); long n=ftell(f)/sizeof(Bar); rewind(f); vector<Bar> b(n); if(fread(b.data(),sizeof(Bar),n,f)!=(size_t)n) return 1; fclose(f);
  f=fopen(v[2],"rb"); int hd[8]; if(fread(hd,4,8,f)!=8) return 1; int N=hd[0],nS=hd[1],nB=hd[2],nA=hd[3],nR=hd[4],nQ=hd[5],nL=hd[6],mode=hd[7];
  vector<double> be(nB*2),rk(nR),qm(nQ); auto rd=[&](vector<double>&x){ if(!x.empty()&&fread(x.data(),8,x.size(),f)!=x.size()) exit(2); }; rd(be);rd(rk);rd(qm);
  // mỗi lệnh: t_in, t_end, dir, fill, plan, bp, slipbp, entrymode | SL[nS] | TPabs[nA] | ladder[nL]
  int W=8+nS+nA+nL; vector<double> T((size_t)N*W); rd(T); fclose(f);
  int nT=1+nA+nR+nQ; vector<float> out((size_t)N*nS*nB*nT*2);
  for(int i=0;i<N;i++){ double*p=&T[(size_t)i*W]; long long t0=(long long)p[0],t1=(long long)p[1]; int d=(int)p[2]; double fill=p[3],plan=p[4],bp=p[5],sb=p[6]; int em=(int)p[7];
    long lo=0,hi=n; while(lo<hi){ long m=(lo+hi)/2; if(b[m].t<t0) lo=m+1; else hi=m; } long i0=lo;
    for(int s=0;s<nS;s++){ double sl=p[8+s], risk=fabs(plan-sl); 
      vector<double> tp(nT); tp[0]=0; for(int k=0;k<nA;k++){ double x=p[8+nS+k],m=plan+d*risk; tp[1+k]=(!(x==x)||d*(x-m)<0)?m:x; } /* TP không gần hơn 1R */ for(int k=0;k<nR;k++) tp[1+nA+k]=plan+d*rk[k]*risk;
      for(int k=0;k<nQ;k++){ double L=0; for(int q=0;q<nL;q++){ double x=p[8+nS+nA+q]; if(!(x==x)) continue; if(d*(x-plan)>=qm[k]*risk){ L=x; break; } } tp[1+nA+nR+k]=L; }
      for(int e=0;e<nB;e++){ float*o=&out[(((size_t)i*nS+s)*nB+e)*nT*2]; double cur=sl; bool moved=false; double trig=be[2*e],off=be[2*e+1]; int left=nT; vector<char> done(nT,0);
        auto fin=[&](int k,double px,int how){ if(done[k]) return; done[k]=1; left--; o[2*k]=(float)(d*(px-fill)/risk); o[2*k+1]=(float)how; };
        long j=i0; double last=fill; bool first=true; double mfe=0;
        for(;j<n&&b[j].t<t1&&left>0;j++){ const Bar&x=b[j]; double sp=x.o*bp/1e4, sl_=x.o*sb/1e4; double H=x.h,Lw=x.l,O=x.o;
          if(j>i0&&b[j].t-b[j-1].t>5*3600) break; // qua phiên
          // giá đóng lệnh: bid cho lệnh mua, ask cho lệnh bán
          double adv=d>0?Lw:H+sp, fav=d>0?H:Lw+sp, op=d>0?O:O+sp;
          if(first&&em==1) adv=d>0?x.c:x.c+sp;            // vào giữa nến theo chiều phá: phía ngược chỉ tính giá đóng
          if(first&&em>=1) op=fill;
          first=false;
          if(d*(op-cur)<=0){ for(int k=0;k<nT;k++) fin(k,op,moved?2:1); break; }     // mở cửa đã qua SL
          for(int k=1;k<nT;k++) if(!done[k]&&tp[k]>0&&d*(op-tp[k])>=0) fin(k,op,3);
          if(d*(adv-cur)<=0){ for(int k=0;k<nT;k++) fin(k,cur-d*sl_,moved?2:1); break; }  // cùng nến chạm cả hai: tính SL trước
          for(int k=1;k<nT;k++) if(!done[k]&&tp[k]>0&&d*(fav-tp[k])>=0) fin(k,tp[k],3);
          double g=d*(fav-plan)/risk; if(g>mfe) mfe=g;
          if(trig>0){ if(off<50){ if(!moved&&mfe>=trig){ cur=plan+d*off*risk; moved=true; } }
                      else if(mfe>=trig){ double ns=plan+d*(mfe-(off-100))*risk; if(d*(ns-cur)>0){ cur=ns; moved=true; } } }   // off>=100: chạy theo sau giá
          // sau khi dời, giá đóng nến đã dưới SL mới thì khớp
          double cl=d>0?x.c:x.c+sp; if(moved&&d*(cl-cur)<=0){ for(int k=0;k<nT;k++) fin(k,cur-d*sl_,2); break; }
          last=cl; }
        for(int k=0;k<nT;k++) fin(k,last,0);
      } } }
  f=fopen(v[3],"wb"); fwrite(out.data(),4,out.size(),f); fclose(f); return 0; }

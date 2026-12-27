// Bộ chạy: mỗi nến đi qua các giá O,H,L,C theo thứ tự bất lợi cho lệnh đang mở
static void tick(double p){ S.bid=p; S.ask=p+S.spread; 
  if(S.ord){ bool f=S.odir>0?S.ask<=S.oprice:S.bid>=S.oprice; if(f){ S.ord=false; double px=S.oprice; S.open(S.odir,px,S.ovol,S.osl,S.otp,S.oid);} }
  OnTick(); double e=S.eq(); if(e>S.peak)S.peak=e; double dd=(S.peak-e)/S.peak*100; if(dd>S.maxDD)S.maxDD=dd; }
// đi từ giá hiện tại tới giá đích, khớp SL/TP/limit đúng mức (có trượt giá qua gap)
static void walk(double to){
  double from=S.bid; bool up=to>from;
  for(int g=0;g<6;g++){
    double hit=to; int what=0;
    if(S.ord){ double lv=S.odir>0?S.oprice-S.spread:S.oprice; if(S.odir>0&&!up&&lv<=from&&lv>=to){hit=lv;what=1;} if(S.odir<0&&up&&lv>=from&&lv<=to){hit=lv;what=1;} }
    if(S.pos&&SessOpen()){ double sl=S.pdir>0?S.psl:S.psl-S.spread, tp=S.pdir>0?S.ptp:S.ptp-S.spread;
      if(S.pdir>0){ if(!up&&sl<=from&&sl>=to){hit=sl;what=2;} if(S.ptp>0&&up&&tp>=from&&tp<=to){hit=tp;what=3;} }
      else { if(up&&sl>=from&&sl<=to){hit=sl;what=2;} if(S.ptp>0&&!up&&tp<=from&&tp>=to){hit=tp;what=3;} } }
    if(!S.pos&&g_pair==PAIR_ASIA&&g_asArm&&!g_asUsed){ double u=g_asH+0.001,w=g_asL-0.001; if(up&&u>from&&u<=to){hit=u;what=1;} if(!up&&w<from&&w>=to){hit=w;what=1;} }
    if(!S.pos&&g_pair==PAIR_SMC) for(int q=0;q<g_nPend;q++){ double lv=g_pend[q].lv; if(g_pend[q].dir>0?(!up&&lv<from&&lv>=hit):(up&&lv>from&&lv<=hit)){hit=lv;what=1;} } // chạm FVG
    if(!what) break;
    if(what==1){ tick(hit); }
    else { S.bid=hit;S.ask=hit+S.spread; S.close((S.pdir>0?hit:hit+S.spread)-(what==2?S.pdir*S.slip:0),what==2?DEAL_REASON_SL:DEAL_REASON_TP); OnTick(); }
    from=hit;
  }
  tick(to);
}
int main(int argc,char**argv){
  std::string file=argv[1]; std::string out; long long from=0,to=4e18; int warm=2500; int restart=0; double bp=0,slipbp=0;
  for(int i=2;i<argc;i++){ std::string a=argv[i]; size_t e=a.find('='); std::string k=a.substr(0,e),v=a.substr(e+1);
    if(k=="sym")_Symbol=string(v); else if(k=="sess")S.sess=atoi(v.c_str()); else if(k=="spread")S.spread=atof(v.c_str()); else if(k=="bp")bp=atof(v.c_str()); else if(k=="slipbp")slipbp=atof(v.c_str()); else if(k=="slip")S.slip=atof(v.c_str()); else if(k=="bal")S.bal=atof(v.c_str()); else if(k=="from")from=atoll(v.c_str()); else if(k=="to")to=atoll(v.c_str()); else if(k=="out")out=v; else if(k=="comm")S.commission=atof(v.c_str()); else if(k=="restart"){restart=atoi(v.c_str());} else if(k=="volstep")S.volstep=atof(v.c_str()); else if(k=="volmin")S.volmin=atof(v.c_str()); else if(k=="partial")S.partial=atof(v.c_str()); else if(k=="lockheld")S.lockheld=atoi(v.c_str()); else if(k=="failclose"){S.failrc=atoi(v.c_str());S.failsec=600;} else if(k=="foreign"){Sim::FO x;x.tk=900000+S.fo.size();sscanf(v.c_str(),"%ld:%d:%lf:%lf:%lf",&x.magic,&x.type,&x.price,&x.sl,&x.vol);S.fo.push_back(x);} else if(k=="maxbars")G_MAXBARS=atoi(v.c_str()); else if(k=="live")S.tester=!atoi(v.c_str()); else if(k=="contract")S.contract=atof(v.c_str()); else if(k=="quiet")S.quiet=atoi(v.c_str()); else if(k=="shift")S.srvshift=atoll(v.c_str()); else SetInput(k,v); }
  FILE*f=fopen(file.c_str(),"r"); char ln[256]; if(!f){perror("data");return 1;}
  while(fgets(ln,256,f)){ long long t;double o,h,l,c,vv=0; if(sscanf(ln,"%lld,%lf,%lf,%lf,%lf,%lf",&t,&o,&h,&l,&c,&vv)>=5){ MqlRates r; r.tick_volume=(long)vv; /*long long vv*/ r.time=t+S.srvshift;r.open=o;r.high=h;r.low=l;r.close=c; S.bars.push_back(r);} } fclose(f);
  int i0=0; while(i0<(int)S.bars.size()&&S.bars[i0].time.v<from)i0++; if(i0<warm)i0=warm;
  S.cur=i0; S.now=S.bars[i0].time; S.bid=S.bars[i0].open;S.ask=S.bid+S.spread; S.peak=S.bal;
  if(bp>0){S.spread=S.bid*bp/1e4;S.ask=S.bid+S.spread;}
  if(OnInit()!=0){printf("INIT FAIL\n");return 1;}
  double start=S.bal;
  for(int i=i0;i<(int)S.bars.size()&&S.bars[i].time.v<to;i++){
    S.cur=i; auto&r=S.bars[i]; S.now=r.time;
    if(restart&&i>i0&&(i-i0)%restart==0){ /* tắt/mở EA ngay đầu nến */ g_nSet=0; g_nMem=0; S.bid=r.open;S.ask=r.open+S.spread; S.cur=i-1; S.now=r.time.v-1; OnInit(); S.cur=i; S.now=r.time; }
    // mở cửa: xét gap qua SL/TP/limit
    double o=r.open; if(bp>0) S.spread=o*bp/1e4; if(slipbp>0) S.slip=o*slipbp/1e4; // bp= spread theo phần vạn giá
    if(S.pos&&SessOpen()){ double b=o,a=o+S.spread; if(S.pdir>0){ if(b<=S.psl){S.bid=b;S.ask=a;S.close(b,DEAL_REASON_SL);} else if(S.ptp>0&&b>=S.ptp){S.bid=b;S.ask=a;S.close(b,DEAL_REASON_TP);} } else { if(a>=S.psl){S.bid=b;S.ask=a;S.close(a,DEAL_REASON_SL);} else if(S.ptp>0&&a<=S.ptp){S.bid=b;S.ask=a;S.close(a,DEAL_REASON_TP);} } }
    tick(o);
    int d=S.pos?S.pdir:0; bool lowFirst;
    if(S.pos) lowFirst=d>0; else if(S.ord) lowFirst=S.odir<0; else lowFirst=r.close>r.open;
    S.now=r.time.v+1;
    if(lowFirst){ walk(r.low); walk(r.high);} else { walk(r.high); walk(r.low);} 
    S.now=r.time.v+PeriodSeconds(g_tf)-1; walk(r.close);
  }
  OnDeinit(0);
  int n=0; for(auto&d:S.deals) if(d.entry==1)n++;
  printf("%s trades=%d bal=%.2f ret=%.2f%% maxDD=%.2f%% rejects=%d open=%d\n",out.c_str(),n,S.bal,(S.bal/start-1)*100,S.maxDD,S.rejects,(int)S.pos);
  if(!out.empty()) for(auto&p:FBUF){ std::string nm=p.first; size_t q=nm.rfind('\\'); nm=out+(nm.find("nhatky")!=std::string::npos?".txt":".csv"); FILE*g=fopen(nm.c_str(),"w"); fwrite(p.second.data(),1,p.second.size(),g); fclose(g);} 
}

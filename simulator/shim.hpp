// Môi trường MQL5 giả lập tối thiểu để chạy nguyên mã EA trên dữ liệu nến
#pragma once
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <ctime>
#include <string>
#include <vector>
#include <map>
#include <algorithm>
#include <type_traits>
typedef unsigned int uint; typedef unsigned short ushort; typedef unsigned char uchar;
#define color int
#include <sys/types.h>
struct datetime{ long long v; datetime(long long x=0):v(x){} operator long long()const{return v;} datetime&operator+=(long long d){v+=d;return *this;} };

struct string{ std::string s; string(){} string(const char*c):s(c?c:""){} string(const std::string&x):s(x){}
  string&operator+=(const string&o){s+=o.s;return *this;} };
inline string operator+(const string&a,const string&b){return string(a.s+b.s);}
inline string operator+(const char*a,const string&b){return string(std::string(a)+b.s);}
inline string operator+(const string&a,const char*b){return string(a.s+b);}
inline bool operator==(const string&a,const string&b){return a.s==b.s;}
inline bool operator!=(const string&a,const string&b){return a.s!=b.s;}
inline bool operator==(const string&a,const char*b){return a.s==b;}
inline bool operator!=(const string&a,const char*b){return a.s!=b;}
template<class T> struct Arr{ std::vector<T> a; T&operator[](long long i){ if(i<0||i>=(long long)a.size()){fprintf(stderr,"ARRAY OUT OF RANGE %lld/%zu\n",(long long)i,a.size());abort();} return a[i];} };
template<class T> int ArrayResize(Arr<T>&x,long long n,int r=0){ if((long long)x.a.capacity()<n) x.a.reserve(n+r); x.a.resize(n); return (int)n; }
template<class T> int ArraySize(Arr<T>&x){return (int)x.a.size();}
template<class T> void ArraySetAsSeries(Arr<T>&,bool){}
struct MqlDateTime{int year,mon,day,hour,min,sec,day_of_week,day_of_year;};
inline long long days_from_civil(long long y,unsigned m,unsigned d){y-=m<=2;long long era=(y>=0?y:y-399)/400;unsigned yoe=(unsigned)(y-era*400);unsigned doy=(153*(m+(m>2?-3:9))+2)/5+d-1;unsigned doe=yoe*365+yoe/4-yoe/100+doy;return era*146097+(long long)doe-719468;}
inline bool TimeToStruct(datetime t,MqlDateTime&d){ long long z=t.v/86400, r=t.v%86400; if(r<0){r+=86400;z--;} d.hour=r/3600;d.min=r%3600/60;d.sec=r%60;d.day_of_week=(int)((z%7+11)%7); long long zz=z+719468; long long era=(zz>=0?zz:zz-146096)/146097;unsigned doe=(unsigned)(zz-era*146097);unsigned yoe=(doe-doe/1460+doe/36524-doe/146096)/365;long long y=(long long)yoe+era*400;unsigned doy=doe-(365*yoe+yoe/4-yoe/100);unsigned mp=(5*doy+2)/153;d.day=doy-(153*mp+2)/5+1;d.mon=mp<10?mp+3:mp-9;d.year=(int)(y+(d.mon<=2));d.day_of_year=0;return true;}
inline datetime StructToTime(MqlDateTime&d){return datetime(days_from_civil(d.year,d.mon,d.day)*86400LL+d.hour*3600+d.min*60+d.sec);}
enum{TIME_DATE=1,TIME_MINUTES=2,TIME_SECONDS=4};
inline string TimeToString(datetime t,int f=3){MqlDateTime d;TimeToStruct(t,d);char b[64];int n=0;if(f&1)n+=sprintf(b+n,"%04d.%02d.%02d",d.year,d.mon,d.day);if(f&2)n+=sprintf(b+n,"%s%02d:%02d",n?" ":"",d.hour,d.min);return string(b);}
inline string DoubleToString(double v,int d=8){char b[64];sprintf(b,"%.*f",d,v);return string(b);}
inline string IntegerToString(long long v){return string(std::to_string(v));}
inline long long StringToInteger(const string&s){return atoll(s.s.c_str());}
inline double StringToDouble(const string&s){return atof(s.s.c_str());}
inline string StringSubstr(const string&s,int a,int n=-1){ if(a>=(int)s.s.size())return string(""); return string(n<0?s.s.substr(a):s.s.substr(a,n)); }
inline int StringSplit(const string&s,ushort c,Arr<string>&r){r.a.clear();if(s.s.empty())return 0;size_t p=0;while(true){size_t q=s.s.find((char)c,p);r.a.push_back(string(s.s.substr(p,q==std::string::npos?q:q-p)));if(q==std::string::npos)break;p=q+1;}return (int)r.a.size();}
inline int StringReplace(string&s,const string&a,const string&b){int n=0;size_t p=0;while((p=s.s.find(a.s,p))!=std::string::npos){s.s.replace(p,a.s.size(),b.s);p+=b.s.size();n++;}return n;}
inline string ShortToString(ushort c){ if(c==0xFEFF) return string("\xEF\xBB\xBF"); char b[2]={(char)c,0}; return string(b);}
template<class A,class B> double MathMax(A a,B b){return a>b?(double)a:(double)b;} template<class A,class B> double MathMin(A a,B b){return a<b?(double)a:(double)b;}
inline double MathSqrt(double a){return sqrt(a);} inline double MathAbs(double a){return fabs(a);} inline double MathFloor(double a){return floor(a);} inline double MathRound(double a){return round(a);}
inline double NormalizeDouble(double v,int d){double p=pow(10,d);return round(v*p)/p;}
struct MqlRates{datetime time;double open,high,low,close;long tick_volume;int spread;long real_volume;};
inline int StringLen(const string&a){return (int)a.s.size();}
inline bool StringToUpper(string&a){for(auto&c:a.s)c=toupper(c);return true;}
inline int StringFind(const string&a,const string&b,int s=0){size_t p=a.s.find(b.s,s);return p==std::string::npos?-1:(int)p;}
enum ENUM_TIMEFRAMES{PERIOD_M1=1,PERIOD_M3=3,PERIOD_M5=5,PERIOD_M15=15,PERIOD_H1=16385};
inline int PeriodSeconds(ENUM_TIMEFRAMES t){return t==PERIOD_H1?3600:(int)t*60;}
// ---- trạng thái mô phỏng
struct Deal{ulong tk;ulong pos;double price,vol,profit;long entry,reason;datetime t;long type;};
struct Sim{ std::vector<MqlRates> bars; int cur=0; double bid=0,ask=0,spread=0.3,slip=0; datetime now=0; double bal=10000; double contract=100;
  double volmin=0.01,volstep=0.01,volmax=100; int digits=2; bool tester=true; double commission=0; // USD/lot/round trip
  bool pos=false; int pdir=0; double pent=0,psl=0,ptp=0,pvol=0; ulong pid=0; datetime ptime=0;
  bool ord=false; int odir=0; double oprice=0,osl=0,otp=0,ovol=0; ulong oid=0;
  ulong next=1000; std::vector<Deal> deals; std::vector<Deal> sel; ulong reqDeal=0; double maxDD=0,peak=0; bool quiet=true; std::string dir="."; int rejects=0; long srvshift=0; int sess=0;
  struct FO{ulong tk;long magic;int type;double price,sl,vol;}; std::vector<FO> fo; ulong osel=0; int failrc=0,failsec=0; long long failt=0; double partial=1; bool lockheld=false; // lệnh chờ của biểu đồ khác, lỗi đóng lệnh, khớp một phần
  double eq(){ return bal+(pos?pdir*((pdir>0?bid:ask)-pent)*pvol*contract:0);}
  void open(int d,double px,double v,double sl,double tp,ulong id){pos=true;pdir=d;pent=px;pvol=v;psl=sl;ptp=tp;pid=id;ptime=now;deals.push_back({next++,id,px,v,0,0,0,now,d>0?0:1});}
  void close(double px,long reason){double pr=pdir*(px-pent)*pvol*contract-commission*pvol;bal+=pr;deals.push_back({next++,pid,px,pvol,pr,1,reason,now,pdir>0?1:0});pos=false;}
} S;
enum{SYMBOL_ASK,SYMBOL_BID,SYMBOL_TRADE_TICK_VALUE_LOSS,SYMBOL_TRADE_TICK_VALUE,SYMBOL_TRADE_TICK_SIZE,SYMBOL_VOLUME_STEP,SYMBOL_VOLUME_MIN,SYMBOL_VOLUME_MAX,SYMBOL_TRADE_STOPS_LEVEL};
string _Symbol="XAUUSD"; int _Digits=2; double _Point=0.01;
inline double SymbolInfoDouble(string,int p){switch(p){case SYMBOL_ASK:return S.ask;case SYMBOL_BID:return S.bid;case SYMBOL_TRADE_TICK_VALUE:case SYMBOL_TRADE_TICK_VALUE_LOSS:return 0.01*S.contract;case SYMBOL_TRADE_TICK_SIZE:return 0.01;case SYMBOL_VOLUME_STEP:return S.volstep;case SYMBOL_VOLUME_MIN:return S.volmin;case SYMBOL_VOLUME_MAX:return S.volmax;}return 0;}
inline long SymbolInfoInteger(string,int){return 0;}
// lịch phiên: 0 = sàn không cho biết, 1 = chỉ số bình thường (GMT), 2 = tuần Giáng sinh 2026 của Exness (thứ Năm nghỉ 18:15, thứ Sáu nghỉ cả ngày)
enum ENUM_DAY_OF_WEEK{SUNDAY,MONDAY,TUESDAY,WEDNESDAY,THURSDAY,FRIDAY,SATURDAY};
inline bool SymbolInfoSessionTrade(string,ENUM_DAY_OF_WEEK w,int k,datetime&a,datetime&b){
  if(S.sess==0||w==SATURDAY) return false;
  if(S.sess==2&&w==FRIDAY) return false;
  if(w==SUNDAY){ if(k) return false; a=23*3600+300;b=86400;return true; }
  if(k==0){ a=0;b=(S.sess==2&&w==THURSDAY)?18*3600+900:22*3600;return true; }
  if(k==1&&w<=WEDNESDAY){ a=23*3600+300;b=86400;return true; }
  if(k==1&&w==THURSDAY&&S.sess==1){ a=23*3600+300;b=86400;return true; }
  return false; }
inline bool SessOpen(){ if(!S.sess) return true; MqlDateTime d;TimeToStruct(S.now,d);long long n=d.hour*3600+d.min*60+d.sec;datetime a,b;for(int k=0;k<3;k++){if(!SymbolInfoSessionTrade(_Symbol,(ENUM_DAY_OF_WEEK)d.day_of_week,k,a,b))break;if(n>=a.v&&n<b.v)return true;}return false;}
enum{ACCOUNT_BALANCE,ACCOUNT_EQUITY,ACCOUNT_CURRENCY,ACCOUNT_LOGIN};
inline double AccountInfoDouble(int p){return p==ACCOUNT_BALANCE?S.bal:S.eq();} inline string AccountInfoString(int){return "USD";} inline long AccountInfoInteger(int){return 1;}
inline int G_MAXBARS=100000; enum{TERMINAL_MAXBARS}; inline long long TerminalInfoInteger(int){return G_MAXBARS;}
enum{MQL_TESTER,MQL_OPTIMIZATION}; inline int MQLInfoInteger(int p){return p==MQL_TESTER?S.tester:0;}
inline datetime TimeCurrent(){return S.now;} inline datetime TimeTradeServer(){return S.now;} inline datetime TimeGMT(){return datetime(S.now.v-S.srvshift);}
inline datetime iTime(string,ENUM_TIMEFRAMES,int k){int i=S.cur-k;return i>=0?S.bars[i].time:datetime(0);}
inline int CopyRates(string,ENUM_TIMEFRAMES,datetime a,datetime b,Arr<MqlRates>&r){r.a.clear();auto lo=std::lower_bound(S.bars.begin(),S.bars.begin()+S.cur+1,a.v,[](const MqlRates&x,long long v){return x.time.v<v;});if(G_MAXBARS>0&&(S.bars.begin()+S.cur)-lo>=G_MAXBARS)return -1;/* như MT5: xin quá Max bars in chart */for(auto it=lo;it!=S.bars.begin()+S.cur+1&&it->time.v<=b.v;++it)r.a.push_back(*it);return (int)r.a.size();}
enum{POSITION_SYMBOL,POSITION_MAGIC,POSITION_IDENTIFIER,POSITION_PRICE_OPEN,POSITION_PRICE_CURRENT,POSITION_TICKET,POSITION_TP,POSITION_SL,POSITION_VOLUME,POSITION_TYPE,POSITION_TIME,POSITION_TYPE_BUY=0,POSITION_TYPE_SELL=1};
enum{ORDER_SYMBOL,ORDER_MAGIC,ORDER_TYPE,ORDER_PRICE_OPEN,ORDER_SL,ORDER_VOLUME_CURRENT};
extern long g_magic;
inline int PositionsTotal(){return S.pos;} inline ulong PositionGetTicket(int){return S.pos?S.pid:0;}
static bool PositionSelectByTicket(ulong t){ return S.pos && (long long)t==(long long)PositionGetTicket(0); }
inline string PositionGetString(int){return _Symbol;}
inline long PositionGetInteger(int p){switch(p){case POSITION_MAGIC:return g_magic;case POSITION_IDENTIFIER:case POSITION_TICKET:return S.pid;case POSITION_TYPE:return S.pdir>0?0:1;case POSITION_TIME:return S.ptime.v;}return 0;}
inline double PositionGetDouble(int p){switch(p){case POSITION_PRICE_OPEN:return S.pent;case POSITION_PRICE_CURRENT:return S.pdir>0?S.bid:S.ask;case POSITION_TP:return S.ptp;case POSITION_SL:return S.psl;case POSITION_VOLUME:return S.pvol;}return 0;}
enum ENUM_ORDER_TYPE{ORDER_TYPE_BUY=0,ORDER_TYPE_SELL=1,ORDER_TYPE_BUY_LIMIT=2,ORDER_TYPE_SELL_LIMIT=3,ORDER_TYPE_BUY_STOP=4,ORDER_TYPE_SELL_STOP=5}; inline bool OrderCalcProfit(int t,string,double v,double a,double b,double&p){p=(t==0?b-a:a-b)*v*S.contract;return true;}
inline int OrdersTotal(){return S.ord+(int)S.fo.size();} inline ulong OrderGetTicket(int i){S.osel=(S.ord&&i==0)?S.oid:S.fo[i-S.ord].tk;return S.osel;}
inline Sim::FO* fsel(){for(auto&x:S.fo)if(x.tk==S.osel)return &x;return nullptr;}
inline string OrderGetString(int){return fsel()?string("KHAC"):_Symbol;} inline long OrderGetInteger(int p){auto*x=fsel();return p==ORDER_TYPE?(x?x->type:(S.odir>0?2:3)):(x?x->magic:g_magic);}
inline double OrderGetDouble(int p){auto*x=fsel();return p==ORDER_PRICE_OPEN?(x?x->price:S.oprice):p==ORDER_SL?(x?x->sl:S.osl):(x?x->vol:S.ovol);}
 inline bool OrderSelect(ulong t){return S.ord&&S.oid==t;}
enum{DEAL_PROFIT,DEAL_SWAP,DEAL_COMMISSION,DEAL_ENTRY,DEAL_ENTRY_IN=0,DEAL_ENTRY_OUT=1,DEAL_PRICE=20,DEAL_VOLUME,DEAL_REASON,DEAL_TYPE,DEAL_MAGIC,DEAL_SYMBOL,DEAL_REASON_SL=4,DEAL_REASON_TP=5,DEAL_TYPE_BUY=0,DEAL_TYPE_SELL=1};
inline bool HistorySelectByPosition(ulong id){S.sel.clear();for(int i=(int)S.deals.size()-1;i>=0&&i>(int)S.deals.size()-50;i--)if(S.deals[i].pos==id)S.sel.push_back(S.deals[i]);return !S.sel.empty();}
inline bool HistorySelect(datetime a,datetime b){S.sel.clear();for(auto&d:S.deals)if(d.t.v>=a.v&&d.t.v<=b.v)S.sel.push_back(d);return true;}
inline int HistoryDealsTotal(){return (int)S.sel.size();} inline ulong HistoryDealGetTicket(int i){return S.sel[i].tk;}
inline Deal* fd(ulong t){for(auto&d:S.sel)if(d.tk==t)return &d;return nullptr;}
inline double HistoryDealGetDouble(ulong t,int p){Deal*d=fd(t);return p==DEAL_PROFIT?d->profit:p==DEAL_PRICE?d->price:p==DEAL_VOLUME?d->vol:0;}
inline long HistoryDealGetInteger(ulong t,int p){Deal*d=fd(t);return p==DEAL_ENTRY?d->entry:p==DEAL_REASON?d->reason:p==DEAL_TYPE?d->type:p==DEAL_MAGIC?g_magic:0;}
inline string HistoryDealGetString(ulong,int){return _Symbol;}
enum{TRADE_RETCODE_MARKET_CLOSED=10018,TRADE_RETCODE_DONE=10009,TRADE_RETCODE_PLACED=10008,TRADE_RETCODE_DONE_PARTIAL=10010,ORDER_TIME_GTC=0};
struct CTrade{uint rc=0;ulong o=0;void SetExpertMagicNumber(long){}void SetDeviationInPoints(int){}bool SetTypeFillingBySymbol(string){return true;}
 bool chk(int d,double px,double sl,double tp){ if(!SessOpen()){rc=10018;S.rejects++;return false;} if(d>0?(sl>=S.bid||(tp>0&&tp<=S.bid)):(sl<=S.ask||(tp>0&&tp>=S.ask))){rc=10016;S.rejects++;return false;}return true;}
 static double part(double v){return S.partial<1?std::max(S.volmin,floor(v*S.partial/S.volstep+1e-9)*S.volstep):v;}
 bool Buy(double v,string,double,double sl,double tp,string){if(!chk(1,S.ask,sl,tp))return false;o=S.next++;S.open(1,S.ask+S.slip,part(v),sl,tp,o);rc=S.partial<1?10010:10009;return true;}
 bool Sell(double v,string,double,double sl,double tp,string){if(!chk(-1,S.bid,sl,tp))return false;o=S.next++;S.open(-1,S.bid-S.slip,part(v),sl,tp,o);rc=S.partial<1?10010:10009;return true;}
 bool lim(int d,double v,double p,double sl,double tp){ if(d>0?p>=S.ask:p<=S.bid){rc=10015;S.rejects++;return false;} o=S.next++;S.ord=true;S.odir=d;S.oprice=p;S.osl=sl;S.otp=tp;S.ovol=v;S.oid=o;rc=10008;return true;}
 bool BuyLimit(double v,double p,string,double sl,double tp,int,int,string){return lim(1,v,p,sl,tp);} bool SellLimit(double v,double p,string,double sl,double tp,int,int,string){return lim(-1,v,p,sl,tp);}
 bool OrderDelete(ulong t){if(S.ord&&S.oid==t){S.ord=false;return true;}return false;}
 bool PositionClose(ulong){if(!S.pos)return false;if(!SessOpen()){rc=10018;S.rejects++;return false;}if(S.failrc){if(!S.failt)S.failt=S.now.v;if(S.now.v-S.failt<S.failsec){rc=S.failrc;S.rejects++;return false;}S.failt=0;}rc=10009;S.close(S.pdir>0?S.bid:S.ask,3);return true;}
 bool PositionModify(ulong,double sl,double tp){if(!SessOpen()||(sl>0&&(S.pdir>0?sl>=S.bid:sl<=S.ask))){rc=10016;S.rejects++;return false;}S.psl=sl;S.ptp=tp;return true;}
 uint ResultRetcode(){return rc;} ulong ResultOrder(){return o;} };
// ---- lịch, đồ họa: chỉ để kiểm tra cú pháp
struct MqlCalendarValue{ulong event_id;};struct MqlCalendarEvent{int importance;};enum{CALENDAR_IMPORTANCE_HIGH=3};
inline bool CalendarValueHistory(Arr<MqlCalendarValue>&v,datetime,datetime,const char*,string){v.a.clear();return true;} inline bool CalendarEventById(ulong,MqlCalendarEvent&){return false;}
enum{OBJ_HLINE,OBJPROP_PRICE,OBJPROP_COLOR,OBJPROP_STYLE,STYLE_DOT,clrDodgerBlue,clrTomato,clrMediumSeaGreen,OBJ_TEXT,OBJPROP_TEXT,OBJPROP_FONTSIZE,OBJPROP_ANCHOR,ANCHOR_LEFT_UPPER,ANCHOR_LEFT_LOWER,clrDeepSkyBlue,clrOrange};
inline bool ObjectSetString(long,string,int,string){return true;}
inline int ObjectFind(long,string){return -1;}inline bool ObjectCreate(long,string,int,int,datetime,double){return true;}inline bool ObjectSetDouble(long,string,int,double){return true;}inline bool ObjectSetInteger(long,string,int,long){return true;}inline int ObjectsDeleteAll(long,string){return 0;}
inline void Comment(string){}
inline std::string pstr(const string&s){return s.s;}inline std::string pstr(const char*s){return s;}inline std::string pstr(long long v){return std::to_string(v);}inline std::string pstr(int v){return std::to_string(v);}inline std::string pstr(double v){return std::to_string(v);}inline std::string pstr(uint v){return std::to_string(v);}
template<class...A> void Print(A...a){ if(S.quiet)return; std::string r; ((r+=pstr(a)),...); printf("[EA] %s\n",r.c_str()); }
inline int GetLastError(){return 0;}
// ---- tệp
enum{FILE_READ=1,FILE_WRITE=2,FILE_TXT=16,FILE_ANSI=32,FILE_SHARE_READ=128,FILE_SHARE_WRITE=256,FILE_COMMON=4096,SEEK_ENDX=2,CP_UTF8=65001,INVALID_HANDLE=-1};
std::vector<FILE*> FH; std::map<std::string,std::string> FBUF; std::vector<std::string> FNM; std::vector<size_t> FPOS;
inline int FileOpen(string n,int fl,short,int){ bool w=fl&FILE_WRITE; if(!w&&!FBUF.count(n.s))return -1; if(!FBUF.count(n.s))FBUF[n.s]=""; FNM.push_back(n.s);FPOS.push_back(0);return (int)FNM.size()-1;}
inline long FileSize(int h){return FBUF[FNM[h]].size();} inline bool FileSeek(int h,long,int){FPOS[h]=FBUF[FNM[h]].size();return true;}
inline uint FileWriteString(int h,string s){auto&b=FBUF[FNM[h]];b+=s.s;FPOS[h]=b.size();return s.s.size();}
inline bool FileIsEnding(int h){return FPOS[h]>=FBUF[FNM[h]].size();}
inline string FileReadString(int h){auto&b=FBUF[FNM[h]];size_t p=FPOS[h],q=b.find('\n',p);if(q==std::string::npos){FPOS[h]=b.size();return string(b.substr(p));}FPOS[h]=q+1;size_t e=q;if(e>p&&b[e-1]=='\r')e--;return string(b.substr(p,e-p));}
inline datetime StringToTime(const string&a){int y,m,d,H=0,M=0;if(sscanf(a.s.c_str(),"%d.%d.%d %d:%d",&y,&m,&d,&H,&M)<3)return datetime(0);std::tm t{};t.tm_year=y-1900;t.tm_mon=m-1;t.tm_mday=d;t.tm_hour=H;t.tm_min=M;return datetime((long long)timegm(&t));}
inline void FileClose(int){} inline bool FolderCreate(string,int){return true;} inline bool FileDelete(string n,int){FBUF.erase(n.s);return true;}
std::map<std::string,double> GV; inline bool GlobalVariableCheck(string n){return GV.count(n.s);} inline double GlobalVariableGet(string n){return GV[n.s];} inline datetime GlobalVariableSet(string n,double v){GV[n.s]=v;return S.now;} inline datetime TimeLocal(){return S.now;} inline void Sleep(int){}
inline bool GlobalVariableTemp(string n){if(GV.count(n.s))return false;GV[n.s]=0;return true;} inline bool GlobalVariableSetOnCondition(string n,double v,double c){if(S.lockheld||!GV.count(n.s)||GV[n.s]!=c)return false;GV[n.s]=v;return true;}
enum{INIT_SUCCEEDED=0,INIT_PARAMETERS_INCORRECT=1};

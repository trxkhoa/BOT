//+------------------------------------------------------------------+
//|                                              TTFM_MemoryBot.mq5  |
//|  Bot tự động theo mô hình ICT / TTrades có bộ nhớ                 |
//|                                                                  |
//|  Mỗi biểu đồ chạy một mô hình, tự chọn theo mã (InpPair):        |
//|  - PHÁ VÙNG Á (XAUUSD, USDJPY): vùng 20:00-00:00 New York, sau    |
//|    nửa đêm giá vượt đỉnh/đáy vùng thì vào theo chiều phá, SL ở    |
//|    phía đối diện, đóng 15:55. Gần như mỗi ngày một lệnh.          |
//|  - VÙNG NHIỄU (NAS100): từ 10:00 tới 15:30, cứ 30 phút xét một    |
//|    lần, giá ra khỏi biên dao động thường ngày thì vào theo chiều. |
//|  - TRƯỚC GIỜ MỞ CỬA (NAS100): vùng 8:30-9:30, sau 9:30 nến M1     |
//|    đóng ngoài vùng thì vào theo chiều phá, SL 0,3 biên độ ngày.   |
//|  - GIỜ CHỐT TOKYO (USDJPY, EURJPY, GBPJPY): ngày 10, 15, 20, 25,  |
//|    30 công ty Nhật mua USD để trả tiền hàng, giá bị đẩy lên tới   |
//|    lúc ngân hàng chốt tỷ giá 9:55 rồi lùi lại. Bot mua USDJPY từ  |
//|    0:00 tới 9:55, bán cả ba cặp từ 9:55 tới 15:00 (giờ Tokyo).    |
//|  - SMC (vàng, NAS100, US500; EURUSD chỉ chạy ảo), khung M1:       |
//|    1. giá lấy đỉnh/đáy ngày trước -> CHoCH M5 -> vào ở FVG;       |
//|    2. phiên mới vượt một phía vùng Á -> BOS/CHoCH M15 cùng chiều; |
//|    3. giá đã qua đỉnh/đáy ngày trước, M15 quét swing ngược chiều  |
//|       rồi đóng lại -> đi tiếp theo chiều chính.                   |
//|  Mỗi lệnh của mọi mô hình có nhãn SMC hoặc ICT, ghi ở comment     |
//|  lệnh, trên biểu đồ, trong nhật ký và tệp dữ liệu.                |
//|  - ICT 10H (SP500, NAS100): quét đỉnh/đáy ngày hoặc tuần trước -> |
//|    phá cấu trúc kèm FVG (M3) trong 10:00-11:00.                   |
//|  - CRT + ABS (NAS100): nến H1 quét đỉnh/đáy phiên trước rồi đóng  |
//|    lại trong vùng, có hấp thụ khối lượng. Mặc định chỉ chạy ảo.   |
//|  Mọi mô hình trong ngày đều ghi kèm trạng thái CRT+ABS. Với vàng, |
//|  bot bỏ cú phá ngược nến D1 đã đóng phá vùng (InpGoldD1).         |
//|  Mọi lệnh gửi lên sàn đều có SL và TP. TP lấy từ mốc giá của      |
//|  chính phương pháp đó (nhóm input 2B), không gần hơn InpTPMinR.   |
//|  CÁCH THOÁT LỆNH (InpExit, nhóm input 0):                         |
//|  - ĐẶT RỒI ĐỂ YÊN: TP nằm ở đỉnh/đáy ngày, đỉnh/đáy tuần hoặc     |
//|    swing H1 chưa bị quét. Gửi lệnh xong, bot không dời SL, không  |
//|    dời TP, không thoát sớm. Bot chỉ chỉnh khối lượng theo Kelly.  |
//|  - THEO PHƯƠNG PHÁP: như bản 5.30, TP theo nhóm 2B, có dời SL.    |
//|  - THANH KHOẢN CÓ DỜI SL: TP ở vùng thanh khoản, vẫn dời SL.      |
//|  Mọi chế độ đều đóng hết trước khi hết phiên (InpDayExit) và khi  |
//|  chạm giới hạn lỗ ngày hoặc lỗ tổng của quỹ.                      |
//|  Quản lý lệnh: lãi InpBE_R thì dời SL về entry. Riêng vùng nhiễu, |
//|  SL chạy theo sau giá InpNoiseTrail (R) kể từ khi lãi mức đó.     |
//|  Vốn mỗi lệnh (InpSizing = Kelly): cược = InpKellyFrac x lợi thế / |
//|  E[R^2] x phần vốn còn được phép lỗ. Lợi thế lấy từ số đo 16      |
//|  năm chia đôi, rồi tự cập nhật theo kết quả trong nhật ký.        |
//|  - Fractal C2/C3 (TTrades): chọn tay bằng InpPair.               |
//|                                                                  |
//|  Mọi phân tích (kể cả setup bị bỏ qua) được ghi thành văn bản và  |
//|  được chấm lại khi có kết quả. EA đọc lại nhật ký khi khởi động.  |
//+------------------------------------------------------------------+
#property copyright "TTFM MemoryBot"
#property version   "5.41"
#property description "Pha vung A, vung nhieu, truoc gio mo cua (NAS100), gio chot Tokyo (USDJPY, EURJPY, GBPJPY), ICT 10h, SMC (vang, NAS100, US500, EURUSD), CRT+ABS, von theo Kelly, ghi nhan SMC / ICT, moi lenh co TP, che do dat roi de yen voi TP o vung thanh khoan"

#include <Trade/Trade.mqh>

//--- kiểu liệt kê -----------------------------------------------------
enum ENUM_TT_PAIR
  {
   PAIR_H4_M15=0,   // H4 -> M15 (bias D1)
   PAIR_H1_M5=1,    // H1 -> M5 (bias D1)
   PAIR_D1_H1=2,    // D1 -> H1 (bias W1)
   PAIR_M15_M1=3,   // M15 -> M1 (bias D1)
   PAIR_ICT_10H=4,  // ICT 10h New York, khung M3 (NAS100, SP500)
   PAIR_ASIA=5,     // Pha vung phien A, khung M3 (XAUUSD, USDJPY)
   PAIR_NOISE=6,    // Vung nhieu phien My, khung M3 (NAS100)
   PAIR_AUTO=7,     // Tu chon theo ma giao dich
   PAIR_CRT_ABS=8,  // CRT + hap thu khoi luong, khung M3 (NAS100, chay ao)
   PAIR_PREOPEN=9,  // Pha vung truoc gio mo cua My, khung M1 (NAS100)
   PAIR_FIX=10,     // Gio chot ty gia Tokyo, khung M1 (USDJPY, EURJPY, GBPJPY)
   PAIR_SMC=11      // SMC: BOS/CHoCH, quet thanh khoan, FVG, khung M1 (XAUUSD, NAS100, US500, EURUSD)
  };
enum ENUM_TT_SIZE
  {
   SIZE_FIXED=0,    // Co dinh theo InpRiskPct
   SIZE_KELLY=1     // Kelly tren phan von duoc phep lo
  };
enum ENUM_TT_ENTRY
  {
   ENTRY_MARKET=0,  // Vao ngay khi du dieu kien
   ENTRY_RETRACE=1  // Dat limit tai muc CISD / Order block
  };
enum ENUM_TT_EXIT
  {
   EXIT_METHOD=0,   // Theo phuong phap: TP nhom 2B, co doi SL (nhu ban 5.30)
   EXIT_LIQ_HOLD=1, // Dat roi de yen: TP o vung thanh khoan, khong doi SL
   EXIT_LIQ_MANAGE=2 // TP o vung thanh khoan, van doi SL
  };
enum ENUM_TT_TP
  {
   TP_FIXED_R=0,    // Theo boi so R
   TP_PROJECTION=1  // Theo projection cua leg manipulation
  };
enum ENUM_TT_TZ
  {
   TZ_AUTO=0,       // Tu nhan dien (live)
   TZ_GMT0=1,       // Server GMT+0 (Exness)
   TZ_EET_US=2,     // Server GMT+2/+3 theo gio mua he My
   TZ_MANUAL=3      // Tu nhap so gio
  };
enum ENUM_TT_MEM
  {
   MEM_LOG_ONLY=0,  // Chi ghi va doi chieu
   MEM_FILTER=1     // Bo setup giong cac mau dang lo
  };
enum ENUM_TT_DIR
  {
   DIR_BOTH=0,      // Ca hai chieu
   DIR_LONG=1,      // Chi mua
   DIR_SHORT=2      // Chi ban
  };

enum ENUM_TT_D1
  {
   D1_OFF=0,        // Tat, vao ca hai chieu
   D1_SKIP=1,       // Bo qua cu pha nguoc nen D1
   D1_HALF=2        // Van vao nhung chi nua rui ro
  };

//--- tham số ----------------------------------------------------------
input group "=== 0. CACH THOAT LENH (mot cong tac) ==="
input ENUM_TT_EXIT  InpExit         = EXIT_LIQ_HOLD; // Cach dat TP va giu lenh
input double        InpLiqMinR      = 3.0;           // Vung thanh khoan phai cach entry it nhat (R)
input double        InpLiqMaxADR    = 1.0;           // Uu tien vung xa nhat trong tam nay (x bien do ngay, tinh tu day/dinh phien)
input int           InpLiqDays      = 60;            // So phien tim dinh/day ngay va tuan chua bi quet
input int           InpLiqH1        = 240;           // So nen H1 tim dinh/day swing chua bi quet, 0 = tat

input group "=== 1. MO HINH ==="
input ENUM_TT_PAIR  InpPair         = PAIR_AUTO;     // Mo hinh / cap khung thoi gian
input bool          InpUseC2        = false;         // Vao lenh mau C2 (tat = chi theo doi ao)
input bool          InpUseC3        = true;          // Vao lenh mau C3 (tat = chi theo doi ao)
input bool          InpUseBias      = false;         // Loc theo bias khung lon
input ENUM_TT_ENTRY InpEntry        = ENTRY_MARKET;  // Cach vao lenh
input ENUM_TT_DIR   InpDirection    = DIR_BOTH;      // Chieu giao dich
input bool          InpNeedFVG      = false;         // Bat buoc co FVG (displacement) sau swing
input bool          InpNeedLevel    = false;         // Bat buoc nen 2 quet muc thanh khoan lon
input int           InpMinScore     = 0;             // Diem hop luu toi thieu (0-100)

input group "=== 2. SL / TP ==="
input double        InpSLBufferATR  = 0.10;          // Dem SL (x ATR khung nho)
input ENUM_TT_TP    InpTPMode       = TP_FIXED_R;    // Cach dat TP
input double        InpTP_R         = 2.0;           // TP theo R (mau C2/C3; mo hinh khac chi dung khi khong tinh duoc moc)
input double        InpProjection   = 2.0;           // Muc projection (2 = -2)
input double        InpMinRR        = 2.0;           // RR toi thieu khi dung projection
input double        InpBE_R         = 1.5;           // Doi SL ve entry khi dat (R), 0 = tat
input double        InpBE_Off       = 0.05;          // SL moi cach entry bao nhieu R (bu phi)
input int           InpMaxHoldHTF   = 0;             // Dong sau N nen khung lon, 0 = tat

input group "=== 2B. TP THEO MOC CUA TUNG PHUONG PHAP (0 = khong dat TP, chi de so sanh khi backtest) ==="
input double        InpTPMinR       = 1.0;           // TP khong gan hon muc nay (R)
input double        InpTPAsia       = 6.0;           // Pha vung A va SMC 2: so lan do rong vung A, tinh tu bien bi pha
input double        InpTPNoise      = 0.60;          // Vung nhieu: x bien do ngay trung binh, tinh tu entry
input double        InpTPPre        = 7.0;           // Truoc gio mo cua: so lan do rong vung, tinh tu bien bi pha
input double        InpTPIct        = 0.50;          // ICT 10h: vi tri trong bien do ngay truoc (0.5 = giua, 1 = phia doi dien)
input double        InpTPFixBuy     = 1.50;          // Tokyo mua: x bien do ngay, tinh tu day cua phien
input double        InpTPFixSell    = 1.00;          // Tokyo ban: x bien do ngay, tinh tu dinh cua phien
input double        InpTPSmc1       = 1.00;          // SMC 1: vi tri trong bien do ngay truoc (1 = dinh/day phia doi dien)
input double        InpTPSmc3       = 2.00;          // SMC 3: x bien do ngay, tinh tu day/dinh cua phien
input double        InpTPCrt        = 1.00;          // CRT+ABS: vi tri trong nen 1 (1 = phia doi dien)

input group "=== 3. THOI GIAN (gio New York) ==="
input bool          InpUseKillzone  = false;         // Chi vao lenh trong killzone
input string        InpKZ_London    = "02:00-05:00"; // London
input string        InpKZ_NewYork   = "07:00-11:00"; // New York AM
input string        InpKZ_Extra     = "";            // Killzone them (de trong = tat)
input bool          InpCloseFriday  = true;          // Dong het lenh cuoi tuan
input string        InpFridayTime   = "16:30";       // Gio dong thu Sau (New York)
input ENUM_TT_TZ    InpServerTZ     = TZ_AUTO;       // Mui gio server
input double        InpManualTZ     = 0;             // So gio lech GMT neu tu nhap

input group "=== 4. RUI RO ==="
input ENUM_TT_SIZE  InpSizing       = SIZE_KELLY;    // Cach tinh von moi lenh
input double        InpKellyFrac    = 1.0;           // Phan Kelly dung (1 = nua Kelly cua so do, vi loi the da chia doi)
input double        InpKellyMaxPct  = 0.50;          // Tran rui ro moi lenh khi dung Kelly (% balance)
input int           InpKellyN0      = 0;             // Trong so cua so do 16 nam (so lenh), 0 = tu tinh
input double        InpMaxOpenRisk  = 1.50;          // Tong rui ro dang mo cua moi bieu do chay bot nay (%), 0 = tat
input double        InpRiskPct      = 0.25;          // Rui ro moi lenh (% balance), chi dung khi InpSizing = co dinh
input double        InpMaxRiskMinLot= 0.75;          // Cho phep lot toi thieu neu rui ro <= (%)
input double        InpMaxLot       = 50.0;          // Lot toi da (chan loi, khong dung de chinh rui ro)
input int           InpMaxTradesDay = 2;             // So lenh toi da / ngay tren bieu do nay
input double        InpDailyLossPct = 2.0;           // Dung ngay khi lo (%), 0 = tat
input double        InpTotalDDPct   = 8.0;           // Khoa bot khi sut tu von goc (%), 0 = tat
input double        InpStartBalance = 0;             // Von goc cua quy (0 = lay luc gan EA)
input double        InpMaxSpread    = 0;             // Spread toi da (don vi gia), 0 = tat

input group "=== 5. TIN TUC ==="
input bool          InpUseNews      = true;          // Tranh tin manh USD
input int           InpNewsBefore   = 5;             // Phut truoc tin
input int           InpNewsAfter    = 5;             // Phut sau tin

input group "=== 6. BO NHO PHAN TICH ==="
input bool          InpJournal      = true;          // Ghi nhat ky van ban + CSV
input bool          InpCommonFolder = true;          // Ghi vao thu muc Common\Files
input ENUM_TT_MEM   InpMemMode      = MEM_LOG_ONLY;  // Cach dung bo nho
input int           InpMemMinN      = 30;            // So mau toi thieu de loc
input double        InpMemMinAvgR   = 0.0;           // Bo setup neu TB R cua mau <= muc nay
input bool          InpLogShadow    = true;          // Theo doi ca setup bi bo qua (lenh ao)

input group "=== 7. ICT 10H (chi dung khi InpPair = ICT 10h) ==="
input string        InpIctWindow    = "10:00-11:00"; // Khung gio xac nhan tin hieu (New York)
input int           InpIctMaxAge    = 120;           // Dinh/day quet con hieu luc (phut)
input string        InpIctDays      = "123";         // Ngay vao lenh: 1 = thu Hai ... 5 = thu Sau
input bool          InpIctMidnight  = true;          // Mua duoi / ban tren gia mo cua nua dem New York
input bool          InpIctPremium   = true;          // Mua nua duoi / ban nua tren bien do ngay truoc

input group "=== 8. PHA VUNG A, VUNG NHIEU, TRUOC GIO MO CUA ==="
input string        InpAsiaRange    = "20:00-00:00"; // Vung phien A (New York)
input string        InpAsiaLast     = "15:45";       // Khong vao lenh pha vung sau gio nay (New York)
input double        InpNoiseSL      = 0.30;          // SL vung nhieu (x bien do ngay trung binh 14 phien)
input double        InpNoiseTrail   = 1.0;           // Vung nhieu: lai muc nay (R) thi SL chay theo sau cung khoang do, 0 = tat
input bool          InpNoiseGap     = true;          // Vung nhieu: chi vao cung chieu khoang trong mo cua
input string        InpPreRange     = "08:30-09:30"; // Truoc gio mo cua: vung gia (New York)
input string        InpPreLast      = "11:00";       // Truoc gio mo cua: khong vao sau gio nay (New York)
input double        InpPreMaxADR    = 0.30;          // Truoc gio mo cua: bo ngay vung rong hon muc nay (x bien do ngay)
input double        InpPreSL        = 0.30;          // Truoc gio mo cua: SL (x bien do ngay trung binh), 0 = phia doi dien cua vung
input double        InpPreBE_R      = 1.0;           // Truoc gio mo cua: doi SL ve entry khi dat (R), 0 = tat

input group "=== 9. CHUNG CHO MO HINH TRONG NGAY (7 va 8) ==="
input bool          InpTestedOnly   = true;          // Lenh that chi tren ma da kiem chung, noi khac chi ghi ao
input double        InpMaxCostR     = 0.10;          // Bo qua khi spread vuot phan nay cua khoang SL
input string        InpDayExit      = "15:55";       // Dong het lenh trong ngay (New York)
input bool          InpSessionExit  = true;          // Dong lenh truoc khi san dong cua som 5 phut

input group "=== 10. CRT + ABS ==="
input ENUM_TT_D1    InpGoldD1       = D1_SKIP;       // Vang: xu ly cu pha vung A nguoc nen D1 da dong pha vung
input double        InpAbsVol       = 1.5;           // Hap thu: khoi luong M15 toi thieu (x trung binh 20 nen)
input bool          InpCrtReal      = false;         // Mo hinh CRT+ABS duoc vao lenh that (mac dinh chi chay ao)

input group "=== 11. GIO CHOT TOKYO (USDJPY, EURJPY, GBPJPY) ==="
input string        InpFixDays      = "10,15,20,25,30"; // Ngay trong thang; trung ngay nghi Nhat thi lui ve ngay lam viec truoc
input bool          InpFixBuy       = true;          // Mua tu 0:00 toi 9:55 gio Tokyo (chi USDJPY)
input bool          InpFixSell      = true;          // Ban tu 9:55 toi InpFixEnd gio Tokyo
input double        InpFixBuySL     = 0.50;          // SL lenh mua (x bien do ngay trung binh 14 phien)
input double        InpFixSellSL    = 0.20;          // SL lenh ban (x bien do ngay trung binh 14 phien)
input string        InpFixEnd       = "15:00";       // Dong lenh ban luc nay (gio Tokyo)

input group "=== 12. SMC (XAUUSD, NAS100, US500, EURUSD) ==="
input string        InpSmcSetups    = "AUTO";        // Thiet lap: 1, 2, 3 hoac ghep (vd "23"); AUTO = vang 23, chi so 1, ma khac 123
input int           InpSmcSwing     = 3;             // So nen moi ben de xac nhan dinh / day swing
input double        InpSmcMinSL     = 0.05;          // Bo tin hieu co SL ngan hon muc nay (x bien do ngay trung binh)
input double        InpSmcBE_R      = 3.0;           // Doi SL ve entry khi dat (R), 0 = tat. SL cua SMC ngan nen can xa hon
input string        InpSmcTime1     = "18:00-09:30"; // Thiet lap 1: khung gio vao lenh (New York)
input string        InpSmcTime2     = "00:00-15:00"; // Thiet lap 2: khung gio vao lenh (New York)
input string        InpSmcTime3     = "06:00-11:00"; // Thiet lap 3: khung gio vao lenh (New York)
input bool          InpSmcUS500Sell = false;         // US500: cho phep lenh BAN that (tat = chi theo doi ao)

input group "=== 13. KHAC ==="
input long          InpMagic        = 26122401;      // Magic number goc (bot tu cong them theo mo hinh)
input int           InpSlippage     = 30;            // Truot gia toi da (points)
input bool          InpShowPanel    = true;          // Hien bang trang thai
input bool          InpDrawLevels   = true;          // Ve muc gia va nhan SMC / ICT len chart

//--- cấu trúc dữ liệu -------------------------------------------------
struct SBar
  {
   datetime          t;       // giờ server
   datetime          ny;      // giờ New York
   double            o;
   double            h;
   double            l;
   double            c;
   double            v;       // khối lượng tick
  };

// Một khung thời gian dùng để đọc CRT
struct SCrt
  {
   long              key;     // nến đang chạy
   bool              has;
   int               n;
   double            o;
   double            h;
   double            l;
   double            c;
   int               cnt;     // số nến đã đóng
   double            ph;      // nến đã đóng gần nhất
   double            pl;
   int               pn;
   int               crt;     // kết quả của nến vừa đóng
   int               brk;
   double            h1;      // vùng nến 1 và nến 2 của lần đóng gần nhất
   double            l1;
   double            ch;
   double            cl;
   double            cc;
  };

struct SCandle
  {
   long              key;
   datetime          ny;
   double            o;
   double            h;
   double            l;
   double            c;
  };

enum ENUM_TT_STATE { ST_WAIT_CISD=0, ST_READY=1, ST_LIMIT=2, ST_OPEN=3, ST_DONE=4 };
enum ENUM_TT_SHADOW { SH_NONE=0, SH_WAITFILL=1, SH_OPEN=2, SH_DONE=3 };

struct SSetup
  {
   string            id;
   int               dir;          // +1 mua, -1 bán
   int               type;         // 2 = C2, 3 = C3
   int               state;
   datetime          tCreated;
   datetime          nyCreated;
   long              refKey;       // key nến tham chiếu (C2)
   int               htfPassed;    // số nến khung lớn đã đóng kể từ khi có setup
   double            c1h;
   double            c1l;
   double            c2o;
   double            c2h;
   double            c2l;
   double            c2c;
   double            swing;        // đáy/đỉnh của nến 2
   datetime          nySwing;
   double            cisd;         // mức CISD
   double            leg0;         // gốc projection
   bool              cisdOk;
   bool              cisdInC2;
   datetime          nyCisd;
   bool              fvg;
   int               bias;
   string            biasRule;
   bool              htfLevel;     // có quét mức thanh khoản lớn không
   string            htfName;
   bool              discount;
   int               score;
   string            session;
   string            ctx;          // trạng thái nến D1 so với lệnh
   double            riskMul;      // hệ số rủi ro của lệnh này
   double            entry;
   double            sl;
   double            tp;
   double            risk;
   double            lot;
   double            riskMoney;
   ulong             ticket;       // lệnh chờ
   ulong             posId;
   datetime          tOpen;
   int               heldHTF;
   bool              beDone;
   double            mfe;
   double            mae;
   bool              decided;
   string            reason;       // lý do bỏ qua
   int               shState;
   double            shEntry;
   double            shSL;
   double            shTP;
   double            shMfe;
   double            shMae;
   datetime          shOpen;
   int               barsReady;    // số nến đã có thể vào lệnh mà chưa vào
   bool              scored;
   int               closeTry;     // số lần chờ lịch sử lệnh cập nhật
   double            c3c;          // giá đóng nến kế tiếp (để chấm lại dự đoán)
   bool              c3Known;
   double            refClose;     // giá đóng của nến tạo setup
   int               lean;         // nhãn của lệnh: 1 = SMC, 2 = ICT, 0 = chưa chấm
   string            tpName;       // mốc giá dùng làm TP
   string            liqMap;       // các vùng thanh khoản phía trước lúc vào lệnh
   int               smc;          // các điều kiện SMC đang đủ, mỗi bit một điều kiện
   int               ict;          // các điều kiện ICT đang đủ
  };

struct SMemRow
  {
   string            sig;
   double            r;
   bool              real;
   string            id;
   bool              use;      // tính vào lợi thế của Kelly: lệnh thật, hoặc lệnh chỉ bị bỏ vì Kelly = 0
   int               lean;     // nhãn SMC / ICT
  };

// Kết quả tính vốn theo Kelly
struct SKelly
  {
   bool              ok;       // có số đo để tính Kelly
   double            mu;       // lợi thế ước tính sau khi học từ nhật ký
   double            m2;
   double            f;        // Kelly đầy đủ (phần của vốn cược)
   int               n;        // số kết quả đã học
   double            avg;      // trung bình thực tế của chúng
   double            z;        // lệch so với số đo gốc, tính bằng độ lệch chuẩn
   double            bank;     // phần vốn được phép lỗ
   double            pct;      // rủi ro mỗi lệnh (% balance)
   double            full;     // rủi ro cao nhất được nhận khi phải dùng lot tối thiểu (% balance)
  };

// FVG đang chờ giá hồi về (thiết lập SMC 1)
struct SPend
  {
   int               dir;
   double            lv;       // mép gần của FVG
   double            org;      // đáy (đỉnh) của nhịp phá = SL
   double            brk;      // swing bị phá
   long              bar;      // nến M5 tạo ra nó
  };

struct SIct
  {
   int               bar;          // nến tạo đỉnh/đáy xa nhất sau khi quét, -1 = chưa quét
   double            ext;          // giá của đỉnh/đáy đó
   bool              used;         // cú quét này đã cho tín hiệu
   bool              day;          // có quét mức ngày trước
   bool              week;         // có quét mức tuần trước
   bool              tkDay;        // mức ngày trước đã bị lấy trong phiên
   bool              tkWeek;       // mức tuần trước đã bị lấy trong phiên
  };

//--- biến toàn cục ----------------------------------------------------
datetime          g_slRetry=0;        // chưa dời được SL thì đợi tới lúc này
datetime          g_closeRetry=0;     // đóng lệnh thất bại: đợi tới lúc này mới gửi lại
string            g_short="";         // các ngày bị rút ngắn trong lịch tuần của sàn
CTrade            g_trade;
ENUM_TT_PAIR      g_pair=PAIR_ICT_10H; // mô hình đang chạy (đã giải mã PAIR_AUTO)
long              g_magic=0;
ENUM_TIMEFRAMES   g_tf;              // khung nhỏ
int               g_tfSec=0;
int               g_tzMode=0;
SBar              g_bars[];
int               g_nBars=0;
SCandle           g_htf[];
int               g_nHtf=0;
SCandle           g_bias[];          // nến ngày (hoặc tuần với D1/H1)
int               g_nBias=0;
SCandle           g_week[];
int               g_nWeek=0;
SCandle           g_curH;
SCandle           g_curB;
SCandle           g_curW;
bool              g_hasH=false;
bool              g_hasB=false;
bool              g_hasW=false;
double            g_asiaH=0;
double            g_asiaL=0;
long              g_asiaDay=0;
int               g_biasNow=0;
string            g_biasRule="chua du du lieu";
SSetup            g_set[];
int               g_nSet=0;
SMemRow           g_mem[];
int               g_nMem=0;
string            g_known[];
string            g_openRow[];         // các dòng đã vào lệnh, dùng khi EA khởi động lại
int               g_nOpenRow=0;
string            g_skipRow[];         // các phân tích đã bỏ qua, dùng để theo dõi tiếp lệnh ảo
int               g_nSkipRow=0;
string            g_closeWhy="bot đóng";
int               g_nKnown=0;
datetime          g_lastBar=0;
datetime          g_lastDone=0;
bool              g_live=false;
bool              g_locked=false;
string            g_lockReason="";
long              g_dayKey=0;
double            g_dayStart=0;
int               g_dayTrades=0;
double            g_baseBal=0;
string            g_fileTxt="";
string            g_fileCsv="";
string            g_lastText="";
int               g_kz[6];           // phút bắt đầu/kết thúc của 3 killzone
int               g_friMin=990;
datetime          g_newsCheck=0;
bool              g_newsBlock=false;
bool              g_newsWarned=false;
double            g_atr=0;
//--- trạng thái mô hình ICT 10h (mảng nến chỉ chứa phiên hiện tại, phiên bắt đầu 18:00 New York)
double            g_iH[];
double            g_iL[];
datetime          g_iNy[];
int               g_iN=0;
long              g_iDay=0;
double            g_iMid=0;          // giá mở cửa nửa đêm New York
double            g_iPrevH=0;        // đỉnh/đáy phiên trước
double            g_iPrevL=0;
SIct              g_ictS;            // quét đỉnh -> tìm lệnh bán
SIct              g_ictB;            // quét đáy -> tìm lệnh mua
int               g_ictA=600;
int               g_ictZ=660;
int               g_dayOut=955;      // giờ đóng hết lệnh trong ngày
//--- bản đồ thanh khoản: đỉnh/đáy từng phiên và từng nến H1 đã đóng
double            g_lqDH[];
double            g_lqDL[];
long              g_lqDK[];
int               g_lqNd=0;
long              g_lqKey=0;
int               g_lqN=0;           // số nến của phiên đang chạy
double            g_lqH=0;
double            g_lqL=0;
double            g_lqHH[];
double            g_lqHL[];
long              g_lqHT[];
int               g_lqNh=0;
long              g_lqHK=0;          // giờ của nến H1 đang chạy, 0 = chưa có
double            g_lqCH=0;
double            g_lqCL=0;
//--- thống kê phiên dùng chung cho phá vùng Á và vùng nhiễu
long              g_ssDay=0;
int               g_ssN=0;
double            g_ssH=0;
double            g_ssL=0;
double            g_ssRange[14];     // biên độ 14 phiên gần nhất
int               g_ssCnt=0;
//--- trạng thái phá vùng Á
double            g_asH=0;
double            g_asL=0;
int               g_asN=0;
bool              g_asArm=false;     // vùng đã xong, đang chờ phá
bool              g_asUsed=false;    // phiên này đã có cú phá
int               g_asA=120;         // phút tính từ 18:00 New York
int               g_asZ=360;
int               g_asLast=1305;
//--- trạng thái vùng nhiễu
double            g_nzAbs[182];      // 13 mốc giờ x 14 phiên
int               g_nzCnt[13];
double            g_nzOpen=0;        // giá mở 9:30
double            g_nzPc=0;          // giá đóng 16:00 phiên trước
double            g_nzLast=0;
double            g_nzSum=0;
int               g_nzTn=0;
bool              g_nzDone=false;    // phiên này đã có tín hiệu
datetime          g_nzMark=0;        // mốc xét gần nhất (New York)
double            g_nzClose=0;
double            g_nzUp=0;
double            g_nzDn=0;
double            g_nzTwap=0;
//--- trạng thái phá vùng trước giờ mở cửa
double            g_pmH=0;
double            g_pmL=0;
int               g_pmN=0;
bool              g_pmArm=false;
bool              g_pmUsed=false;
double            g_pmNH=0;          // đỉnh, đáy từ 18:00 tới lúc mở cửa
double            g_pmNL=0;
int               g_pmA=510;
int               g_pmZ=570;
int               g_pmLast=660;
//--- trạng thái giờ chốt Tokyo
int               g_fxEnd=900;
long              g_fxBuy=0;         // ngày Tokyo đã xử lý xong lệnh mua, lệnh bán
long              g_fxSell=0;
long              g_fxDay=-1;        // kết quả tra lịch của ngày gần nhất
int               g_fxNum=0;
//--- cấu trúc thị trường dùng cho SMC và để chấm nhãn: 0 = M5, 1 = M15, 2 = H1 (nến tính từ 18:00 New York)
#define ZN 3
#define ZB 400
double            g_zh[ZN][ZB];      // vòng nhớ 400 nến gần nhất của từng khung
double            g_zl[ZN][ZB];
double            g_zc[ZN][ZB];
long              g_zt[ZN];          // số nến đã đóng
bool              g_zHas[ZN];        // nến đang chạy
long              g_zKey[ZN];
double            g_zkH[ZN];
double            g_zkL[ZN];
double            g_zkC[ZN];
double            g_zSH[ZN];         // đỉnh, đáy swing gần nhất đã xác nhận
double            g_zSL[ZN];
long              g_zjH[ZN];
long              g_zjL[ZN];
bool              g_zuH[ZN];         // swing đó đã bị phá (nến đóng qua)
bool              g_zuL[ZN];
int               g_zTr[ZN];         // chiều của lần phá gần nhất
long              g_zBk[ZN];         // nến của lần phá gần nhất
long              g_zSwB[ZN];        // nến gần nhất quét đáy swing rồi đóng lại trên (ủng hộ mua), quét đỉnh (ủng hộ bán)
long              g_zSwS[ZN];
int               g_evBk=0;          // sự kiện M15 vừa có ở nến này: phá cấu trúc, quét swing
bool              g_evCh=false;
double            g_evOrg=0;
double            g_evLv=0;
int               g_evSw=0;
double            g_evExt=0;
double            g_evSwL=0;
SPend             g_pend[];
int               g_nPend=0;
long              g_zsDay=0;         // phiên hiện tại 18:00-17:00 New York
int               g_zsN=0;
double            g_zsH=0;
double            g_zsL=0;
double            g_pdH=0;           // đỉnh, đáy của phiên đủ dài gần nhất
double            g_pdL=0;
double            g_zaH=0;           // vùng Á
double            g_zaL=0;
int               g_zaN=0;
double            g_zMid=0;          // giá mở cửa nửa đêm New York
bool              g_smcOn[4];        // thiết lập được bật
long              g_smcUsed[4];      // phiên đã dùng xong thiết lập này
int               g_smcA[4];         // khung giờ, tính từ 18:00 New York
int               g_smcZ[4];
//--- CRT + ABS
SCrt              g_cD1,g_cH4,g_cH1;
double            g_ssPH=0;          // đỉnh, đáy phiên trước
double            g_ssPL=0;
long              g_vKey=0;          // nến M15 đang chạy
bool              g_vHas=false;
double            g_vV=0,g_vD=0,g_vO=0,g_vH=0,g_vL=0,g_vC=0;
double            g_vRing[20];
int               g_vCnt=0;
double            g_abRatio=0;       // nến M15 vừa đóng: khối lượng so với trung bình
double            g_abPos=0.5;
double            g_abDelta=0;
bool              g_xHas=false;      // đỉnh, đáy đang có của nến H1 và chất lượng nến M15 tạo ra chúng
double            g_xH=0,g_xL=0,g_loR=0,g_loP=0,g_hiR=0,g_hiP=0;

//+------------------------------------------------------------------+
//| THỜI GIAN                                                         |
//+------------------------------------------------------------------+
datetime NthSunday(int y,int m,int n)
  {
   MqlDateTime d;
   TimeToStruct((datetime)0,d);
   d.year=y; d.mon=m; d.day=1; d.hour=0; d.min=0; d.sec=0;
   datetime t=StructToTime(d);
   TimeToStruct(t,d);
   int add=(7-d.day_of_week)%7+7*(n-1);
   return((datetime)((long)t+(long)add*86400));
  }

int      g_dstYear=0;
datetime g_dstA=0;
datetime g_dstB=0;

bool IsUSDST(datetime utc)
  {
   MqlDateTime d;
   TimeToStruct(utc,d);
   if(d.year!=g_dstYear)
     {
      g_dstYear=d.year;
      g_dstA=(datetime)((long)NthSunday(d.year,3,2)+7*3600);
      g_dstB=(datetime)((long)NthSunday(d.year,11,1)+6*3600);
     }
   return(utc>=g_dstA && utc<g_dstB);
  }

datetime ServerToUTC(datetime s)
  {
   if(g_tzMode==TZ_GMT0) return(s);
   if(g_tzMode==TZ_EET_US)
     {
      datetime u=(datetime)((long)s-2*3600);
      if(IsUSDST(u)) u=(datetime)((long)s-3*3600);
      return(u);
     }
   return((datetime)((long)s-(long)MathRound(InpManualTZ*3600.0)));
  }

datetime ToNY(datetime s)
  {
   datetime u=ServerToUTC(s);
   return((datetime)((long)u-(IsUSDST(u)?4:5)*3600));
  }

int  MinuteOfDay(datetime t) { return((int)(((long)t%86400)/60)); }
datetime ToJST(datetime s)   { return((datetime)((long)ServerToUTC(s)+9*3600)); }   // Nhật không đổi giờ mùa hè

// Ngày giao dịch bắt đầu 18:00 New York
long DayKey(datetime ny)  { return(((long)ny+6*3600)/86400); }
long WeekKey(datetime ny) { return((DayKey(ny)+3)/7); }

// Mô hình trong ngày: vào theo giá thị trường, đóng hết trước 16:00 New York
bool IsDayPair() { return(g_pair==PAIR_ICT_10H || g_pair==PAIR_ASIA || g_pair==PAIR_NOISE || g_pair==PAIR_CRT_ABS || g_pair==PAIR_PREOPEN || g_pair==PAIR_FIX || g_pair==PAIR_SMC); }

// Số phút tính từ lúc mở phiên 18:00 New York
int  Rel(int m) { return((m-1080+1440)%1440); }

long HtfKey(datetime ny)
  {
   long x=(long)ny+6*3600;
   if(g_pair==PAIR_H4_M15) return(x/14400);
   if(g_pair==PAIR_H1_M5)  return(x/3600);
   if(g_pair==PAIR_D1_H1)  return(x/86400);
   if(IsDayPair()) return(x/3600);
   return(x/900);
  }

long BiasKey(datetime ny)
  {
   if(g_pair==PAIR_D1_H1) return(WeekKey(ny));
   return(DayKey(ny));
  }

int ParseHM(string s)
  {
   string p[];
   if(StringSplit(s,':',p)!=2) return(-1);
   return((int)StringToInteger(p[0])*60+(int)StringToInteger(p[1]));
  }

void ParseKZ(string s,int slot)
  {
   g_kz[slot*2]=-1; g_kz[slot*2+1]=-1;
   string p[];
   if(StringSplit(s,'-',p)!=2) return;
   int a=ParseHM(p[0]);
   int b=ParseHM(p[1]);
   if(a<0 || b<0) return;
   g_kz[slot*2]=a; g_kz[slot*2+1]=b;
  }

bool InKZ(datetime ny)
  {
   int m=MinuteOfDay(ny);
   for(int i=0;i<3;i++)
     {
      int a=g_kz[i*2];
      int b=g_kz[i*2+1];
      if(a<0) continue;
      if(a<=b) { if(m>=a && m<b) return(true); }
      else     { if(m>=a || m<b) return(true); }
     }
   return(false);
  }

string SessionName(datetime ny)
  {
   int m=MinuteOfDay(ny);
   if(m>=1200 || m<0)      return("ASIA");
   if(m>=120 && m<300)     return("LONDON");
   if(m>=420 && m<660)     return("NY_AM");
   if(m>=660 && m<810)     return("NY_LUNCH");
   if(m>=810 && m<960)     return("NY_PM");
   return("NGOAI_PHIEN");
  }

string TStr(datetime t) { return(TimeToString(t,TIME_DATE|TIME_MINUTES)); }
string P(double v)      { return(DoubleToString(v,_Digits)); }

//+------------------------------------------------------------------+
//| TỆP NHẬT KÝ                                                       |
//+------------------------------------------------------------------+
int FileFlags()
  {
   int f=FILE_READ|FILE_WRITE|FILE_TXT|FILE_ANSI|FILE_SHARE_READ|FILE_SHARE_WRITE;
   if(InpCommonFolder) f|=FILE_COMMON;
   return(f);
  }

void AppendFile(string name,string text)
  {
   if(!InpJournal || (bool)MQLInfoInteger(MQL_OPTIMIZATION)) return;
   int h=FileOpen(name,FileFlags(),(short)9,CP_UTF8);
   if(h==INVALID_HANDLE)
     {
      Print("Khong mo duoc tep nhat ky ",name," loi ",GetLastError());
      return;
     }
   if(FileSize(h)==0) FileWriteString(h,ShortToString((ushort)0xFEFF));
   FileSeek(h,0,SEEK_END);
   FileWriteString(h,text);
   FileClose(h);
  }

string PairName()
  {
   if(g_pair==PAIR_H4_M15) return("H4-M15");
   if(g_pair==PAIR_H1_M5)  return("H1-M5");
   if(g_pair==PAIR_D1_H1)  return("D1-H1");
   if(g_pair==PAIR_ICT_10H) return("ICT10H");
   if(g_pair==PAIR_ASIA)    return("PHAVUNGA");
   if(g_pair==PAIR_NOISE)   return("VUNGNHIEU");
   if(g_pair==PAIR_CRT_ABS) return("CRTABS");
   if(g_pair==PAIR_PREOPEN) return("TRUOCMOCUA");
   if(g_pair==PAIR_FIX)     return("CHOTTOKYO");
   if(g_pair==PAIR_SMC)     return("SMC");
   return("M15-M1");
  }

string DirName(int d) { return(d>0?"MUA":"BÁN"); }
string BiasName(int b) { if(b>0) return("TĂNG"); if(b<0) return("GIẢM"); return("TRUNG TÍNH"); }

// "Dấu vân tay" của setup dùng để tìm các lần phân tích giống nhau
string Signature(SSetup &s)
  {
   if(s.type==10)
      return("ICT10H|"+(s.dir>0?"MUA":"BAN")+"|"+(s.cisdInC2?"TUAN":"NGAY")+"|"+(s.discount?"DUBO":"THIEU"));
   if(s.type==11)
     {
      double w=(s.c2h>0?(s.c1h-s.c1l)/s.c2h:0);
      return("PHAVUNGA|"+(s.dir>0?"MUA":"BAN")+"|"+s.session+"|"+(w<0.22?"HEP":(w>0.35?"RONG":"VUA"))+(s.ctx!=""?"|"+s.ctx:""));
     }
   if(s.type==12)
      return("VUNGNHIEU|"+(s.dir>0?"MUA":"BAN")+"|"+(MinuteOfDay(s.nyCreated)<=630?"SOM":(MinuteOfDay(s.nyCreated)<=780?"TRUA":"MUON"))+"|"+(s.discount?"GAPTHUAN":"GAPNGUOC"));
   if(s.type==13)
      return("CRTABS|"+(s.dir>0?"MUA":"BAN")+"|"+s.session+"|"+(s.c2o>=2.5?"KLCAO":"KLVUA")+"|"+s.ctx);
   if(s.type==14)
      return("TRUOCMOCUA|"+(s.dir>0?"MUA":"BAN")+"|"+(MinuteOfDay(s.nyCreated)<=576?"SOM":"MUON")+"|"+(s.discount?"PHADEM":"TRONGDEM"));
   if(s.type==15)
      return("CHOTTOKYO|"+(s.dir>0?"MUA":"BAN")+"|NGAY"+IntegerToString(s.score));
   if(s.type>=16)
      return("SMC"+IntegerToString(s.type-15)+"|"+(s.dir>0?"MUA":"BAN")+"|"+(s.type==18?"QUET":(s.cisdInC2?"CHOCH":"BOS"))+"|"+(s.discount?"H1THUAN":"H1NGUOC"));
   string b="BIAS0";
   if(s.bias==s.dir)  b="THUAN";
   if(s.bias==-s.dir) b="NGUOC";
   return(PairName()+"|C"+IntegerToString(s.type)+"|"+(s.dir>0?"MUA":"BAN")+"|"+s.session+"|"+b);
  }

void MemAdd(string sig,double r,bool real,string id,bool use,int lean)
  {
   ArrayResize(g_mem,g_nMem+1,256);
   g_mem[g_nMem].sig=sig;
   g_mem[g_nMem].r=r;
   g_mem[g_nMem].real=real;
   g_mem[g_nMem].id=id;
   g_mem[g_nMem].use=use;
   g_mem[g_nMem].lean=lean;
   g_nMem++;
  }

void MemStats(string sig,int &n,int &wins,double &avg,string &last)
  {
   n=0; wins=0; avg=0; last="";
   int shown=0;
   for(int i=g_nMem-1;i>=0;i--)
     {
      if(g_mem[i].sig!=sig) continue;
      n++;
      avg+=g_mem[i].r;
      if(g_mem[i].r>0) wins++;
      if(shown<3)
        {
         last+=(shown>0?"; ":"")+g_mem[i].id+" ("+DoubleToString(g_mem[i].r,2)+"R)";
         shown++;
        }
     }
   if(n>0) avg/=n;
  }

string LeanName(int c) { return(c==1?"SMC":(c==2?"ICT":"?")); }
int    LeanCode(string t) { return(StringFind(t,"SMC")==0?1:(StringFind(t,"ICT")==0?2:0)); }
int    Bits(int v) { int n=0; for(int i=0;i<5;i++) if(((v>>i)&1)==1) n++; return(n); }

// Kết quả lệnh thật theo nhãn
void LeanStats(int lean,int &n,int &wins,double &sum)
  {
   n=0; wins=0; sum=0;
   for(int i=0;i<g_nMem;i++)
     {
      if(!g_mem[i].real || g_mem[i].lean!=lean) continue;
      n++; sum+=g_mem[i].r;
      if(g_mem[i].r>0.02) wins++;
     }
  }

bool IsKnown(string id)
  {
   for(int i=g_nKnown-1;i>=0;i--)
      if(g_known[i]==id) return(true);
   return(false);
  }

void AddKnown(string id)
  {
   ArrayResize(g_known,g_nKnown+1,256);
   g_known[g_nKnown]=id;
   g_nKnown++;
  }

// Đọc lại nhật ký CSV khi khởi động để bot nhớ các lần phân tích trước
void LoadMemory()
  {
   g_nMem=0; g_nKnown=0; g_nOpenRow=0; g_nSkipRow=0;
   if(!InpJournal) return;
   int f=FILE_READ|FILE_TXT|FILE_ANSI|FILE_SHARE_READ|FILE_SHARE_WRITE;
   if(InpCommonFolder) f|=FILE_COMMON;
   int h=FileOpen(g_fileCsv,f,(short)9,CP_UTF8);
   if(h==INVALID_HANDLE)
     {
      Print("Bo nho trong: chua co nhat ky ",g_fileCsv);
      return;
     }
   while(!FileIsEnding(h))
     {
      string line=FileReadString(h);
      string p[];
      int k=StringSplit(line,';',p);
      if(k<6) continue;
      if(p[0]=="PHANTICH") AddKnown(p[1]);
      if(p[0]=="PHANTICH" && k>=26 && (p[5]=="VAOLENH" || p[5]=="LIMIT"))
        {
         ArrayResize(g_openRow,g_nOpenRow+1,128);
         g_openRow[g_nOpenRow]=line;
         g_nOpenRow++;
        }
      if(p[0]=="PHANTICH" && k>=26 && p[5]=="BOQUA")
        {
         ArrayResize(g_skipRow,g_nSkipRow+1,512);
         g_skipRow[g_nSkipRow]=line;
         g_nSkipRow++;
        }
      if(p[0]=="KETQUA")   MemAdd(p[2],StringToDouble(p[3]),p[4]=="THAT",p[1],p[4]=="THAT" || (k>=14 && StringFind(p[13],"Kelly")==0),k>=15?LeanCode(p[14]):0);
     }
   FileClose(h);
   Print("Da doc bo nho: ",IntegerToString(g_nKnown)," phan tich, ",IntegerToString(g_nMem)," ket qua");
  }

void LeanRead(SSetup &s,string &p[])
  {
   if(ArraySize(p)<31) return;
   s.lean=LeanCode(p[28]); s.smc=(int)StringToInteger(p[29]); s.ict=(int)StringToInteger(p[30]);
  }

// Lệnh ảo chưa có kết quả khi EA tắt: dựng lại để phần nạp lịch sử chấm nốt
void RestoreShadows()
  {
   if(!InpLogShadow) return;
   int from=(g_nSkipRow>200?g_nSkipRow-200:0);
   int n=0;
   for(int i=from;i<g_nSkipRow;i++)
     {
      string p[];
      if(StringSplit(g_skipRow[i],';',p)<26) continue;
      double en=StringToDouble(p[20]);
      double sl=StringToDouble(p[21]);
      datetime t0=StringToTime(p[3]);
      if(MathAbs(en-sl)<_Point || t0<=g_lastDone) continue;
      if(p[6]=="mất swing trước khi vào lệnh") continue;
      if((sl<en)!=(StringSubstr(p[1],StringLen(p[1])-1)=="M")) continue;     // SL nằm sai phía so với chiều lệnh: lúc đầu không theo dõi thì cũng không dựng lại
      bool done=false;
      for(int k=g_nMem-1;k>=0;k--) if(g_mem[k].id==p[1]) { done=true; break; }
      if(done) continue;
      SSetup s;
      ResetSetup(s);
      s.id=p[1]; s.reason=p[6]; s.decided=true; s.scored=true;
      s.type=(int)StringToInteger(p[25]);
      s.dir=(sl<en?1:-1);
      string q[];
      if(s.type<10 && StringSplit(p[2],'|',q)>=4) s.session=q[3];
      if(s.type==11 || s.type==13)
        {
         int nq=StringSplit(p[2],'|',q);
         if(nq>=4) s.session=q[2];
         if(nq>=5) s.ctx=q[4];
        }
      s.bias=(int)StringToInteger(p[7]);
      s.score=(int)StringToInteger(p[8]);
      s.htfLevel=(p[9]=="1");
      s.cisdInC2=(p[10]=="1");
      s.fvg=(p[11]=="1");
      s.discount=(p[12]=="1");
      s.entry=en; s.sl=sl; s.tp=StringToDouble(p[22]); s.risk=MathAbs(en-sl);
      s.c1h=StringToDouble(p[13]); s.c1l=StringToDouble(p[14]); s.c2o=StringToDouble(p[15]); s.c2h=StringToDouble(p[16]);
      s.nyCreated=StringToTime(p[4]);
      LeanRead(s,p);
      s.shEntry=en; s.shSL=sl; s.shTP=s.tp; s.shOpen=t0; s.shState=(MarketEntry(s)?SH_OPEN:SH_WAITFILL);
      ArrayResize(g_set,g_nSet+1,64);
      g_set[g_nSet]=s;
      g_nSet++; n++;
     }
   if(n>0) Print("Theo doi tiep ",IntegerToString(n)," lenh ao tu nhat ky");
  }

//+------------------------------------------------------------------+
//| BIAS                                                              |
//+------------------------------------------------------------------+
void UpdateBias()
  {
   int n=g_nBias;
   if(n<2) { g_biasNow=0; g_biasRule="chưa đủ dữ liệu"; return; }
   SCandle a=g_bias[n-2];
   SCandle b=g_bias[n-1];
   string tf=(g_pair==PAIR_D1_H1?"W1":"D1");
   if(b.c>a.h) { g_biasNow=1;  g_biasRule=tf+" đóng cửa trên đỉnh nến trước -> tiếp diễn tăng"; return; }
   if(b.c<a.l) { g_biasNow=-1; g_biasRule=tf+" đóng cửa dưới đáy nến trước -> tiếp diễn giảm"; return; }
   bool up=(b.h>a.h);
   bool dn=(b.l<a.l);
   if(up && !dn) { g_biasNow=-1; g_biasRule=tf+" quét đỉnh nến trước rồi đóng lại vào trong -> nhắm đáy nến trước"; return; }
   if(dn && !up) { g_biasNow=1;  g_biasRule=tf+" quét đáy nến trước rồi đóng lại vào trong -> nhắm đỉnh nến trước"; return; }
   g_biasNow=0;
   g_biasRule=(up && dn)?tf+" quét cả hai đầu -> không có bias":tf+" nằm trọn trong nến trước -> không có bias";
  }

//+------------------------------------------------------------------+
//| CISD: mức mở cửa của chuỗi nến ngược chiều đã chạy vào swing       |
//+------------------------------------------------------------------+
bool FindCISD(SSetup &s,datetime nyFrom,datetime nyTo)
  {
   int k=-1;
   double ext=0;
   for(int i=g_nBars-1;i>=0;i--)
     {
      if(g_bars[i].ny>=nyTo) continue;
      if(g_bars[i].ny<nyFrom) break;
      double v=(s.dir>0?g_bars[i].l:g_bars[i].h);
      if(k<0 || (s.dir>0 && v<ext) || (s.dir<0 && v>ext)) { k=i; ext=v; }
     }
   if(k<0) return(false);
   s.nySwing=g_bars[k].ny;
   int j=k;
   int guard=0;
   while(j>0 && guard<20)
     {
      bool opp=(s.dir>0?g_bars[j].c<g_bars[j].o:g_bars[j].c>g_bars[j].o);
      if(opp) break;
      j--; guard++;
     }
   if(guard>=20 || j<=0) return(false);
   while(j>0)
     {
      bool opp=(s.dir>0?g_bars[j-1].c<g_bars[j-1].o:g_bars[j-1].c>g_bars[j-1].o);
      if(!opp) break;
      j--;
     }
   s.cisd=g_bars[j].o;
   s.leg0=(s.dir>0?g_bars[j].h:g_bars[j].l);
   // kiểm tra CISD đã xảy ra chưa trên các nến sau swing
   for(int i=k;i<g_nBars;i++)
     {
      bool brk=(s.dir>0?g_bars[i].c>s.cisd:g_bars[i].c<s.cisd);
      if(brk)
        {
         s.cisdOk=true;
         s.nyCisd=g_bars[i].ny;
         s.cisdInC2=(g_bars[i].ny<nyTo);
         break;
        }
     }
   return(true);
  }

bool HasFVG(SSetup &s)
  {
   for(int i=g_nBars-1;i>=2;i--)
     {
      if(g_bars[i-2].ny<s.nySwing) break;
      if(s.dir>0 && g_bars[i].l>g_bars[i-2].h) return(true);
      if(s.dir<0 && g_bars[i].h<g_bars[i-2].l) return(true);
     }
   return(false);
  }

// Nến 2 có quét một mức thanh khoản lớn hơn không
void CheckHTFLevel(SSetup &s)
  {
   s.htfLevel=false; s.htfName="không";
   double lo=s.c2l;
   double hi=s.c2h;
   double lvl[8];
   string nm[8];
   int n=0;
   if(g_nBias>0)
     {
      string w=(g_pair==PAIR_D1_H1?"W":"D");
      lvl[n]=(s.dir>0?g_bias[g_nBias-1].l:g_bias[g_nBias-1].h);
      nm[n]=(s.dir>0?"đáy "+w+"1 trước":"đỉnh "+w+"1 trước"); n++;
     }
   if(g_nWeek>0 && g_pair!=PAIR_D1_H1)
     {
      lvl[n]=(s.dir>0?g_week[g_nWeek-1].l:g_week[g_nWeek-1].h);
      nm[n]=(s.dir>0?"đáy tuần trước":"đỉnh tuần trước"); n++;
     }
   if(g_asiaH>0 && g_pair!=PAIR_D1_H1 && g_asiaDay==DayKey(s.nyCreated))
     {
      lvl[n]=(s.dir>0?g_asiaL:g_asiaH);
      nm[n]=(s.dir>0?"đáy phiên Á":"đỉnh phiên Á"); n++;
     }
   for(int i=0;i<n;i++)
     {
      bool hit=(s.dir>0?(lo<lvl[i] && s.c2c>lvl[i]):(hi>lvl[i] && s.c2c<lvl[i]));
      if(!hit) continue;
      if(s.htfLevel) s.htfName+=" + "+nm[i];
      else           s.htfName=nm[i];
      s.htfLevel=true;
     }
  }

void CalcScore(SSetup &s,datetime nyNow)
  {
   int k=0;
   if(s.bias==s.dir)  k+=25;
   if(s.htfLevel)     k+=20;
   if(InKZ(nyNow))    k+=20;
   if(s.cisdInC2)     k+=15;
   if(s.fvg)          k+=10;
   if(s.discount)     k+=10;
   s.score=k;
  }

//+------------------------------------------------------------------+
//| TẠO SETUP KHI NẾN KHUNG LỚN ĐÓNG                                  |
//+------------------------------------------------------------------+
void ResetSetup(SSetup &s)
  {
   s.id=""; s.dir=0; s.type=0; s.state=ST_DONE; s.tCreated=0; s.nyCreated=0; s.refKey=0; s.htfPassed=0;
   s.c1h=0; s.c1l=0; s.c2o=0; s.c2h=0; s.c2l=0; s.c2c=0; s.swing=0; s.nySwing=0; s.cisd=0; s.leg0=0;
   s.cisdOk=false; s.cisdInC2=false; s.nyCisd=0; s.fvg=false; s.bias=0; s.biasRule=""; s.htfLevel=false;
   s.htfName=""; s.discount=false; s.score=0; s.session=""; s.ctx=""; s.riskMul=1.0; s.entry=0; s.sl=0; s.tp=0; s.risk=0; s.lot=0;
   s.riskMoney=0; s.ticket=0; s.posId=0; s.tOpen=0; s.heldHTF=0; s.beDone=false; s.mfe=0; s.mae=0;
   s.decided=false; s.reason=""; s.shState=SH_NONE; s.shEntry=0; s.shSL=0; s.shTP=0; s.shMfe=0; s.shMae=0;
   s.shOpen=0; s.barsReady=0; s.scored=false; s.closeTry=0; s.c3c=0; s.c3Known=false; s.refClose=0;
   s.lean=0; s.smc=0; s.ict=0; s.tpName=""; s.liqMap="";
  }

void AddSetup(int dir,int type,SCandle &c1,SCandle &c2,SCandle &last,datetime tServer,datetime nyEnd)
  {
   if(InpDirection==DIR_LONG && dir<0)  return;
   if(InpDirection==DIR_SHORT && dir>0) return;
   SSetup s;
   ResetSetup(s);
   s.dir=dir; s.type=type; s.state=ST_WAIT_CISD;
   s.tCreated=tServer; s.nyCreated=last.ny; s.refKey=c2.key;
   s.c1h=c1.h; s.c1l=c1.l; s.c2o=c2.o; s.c2h=c2.h; s.c2l=c2.l; s.c2c=c2.c;
   s.swing=(dir>0?c2.l:c2.h);
   s.refClose=last.c;
   s.id=_Symbol+"-"+PairName()+"-"+TimeToString(c2.ny,TIME_DATE|TIME_MINUTES)+"-C"+IntegerToString(type)+(dir>0?"M":"B");
   StringReplace(s.id," ","_");
   if(IsKnown(s.id)) return;
   if(!FindCISD(s,c2.ny,nyEnd)) return;
   s.bias=g_biasNow; s.biasRule=g_biasRule;
   CheckHTFLevel(s);
   // vị trí giá trong biên độ hai nến: dưới 50% là discount, trên 50% là premium
   double hi=MathMax(c1.h,c2.h);
   double lo=MathMin(c1.l,c2.l);
   double eq=(hi+lo)/2.0;
   s.discount=(dir>0?last.c<=eq:last.c>=eq);
   if(s.cisdOk) s.state=ST_READY;
   ArrayResize(g_set,g_nSet+1,64);
   g_set[g_nSet]=s;
   g_nSet++;
  }

void DetectSetups(datetime tServer,datetime nyEnd)
  {
   if(IsDayPair()) return;
   int n=g_nHtf;
   if(n>=2)
     {
      SCandle a=g_htf[n-2];
      SCandle b=g_htf[n-1];
      bool bull=(b.l<a.l && b.c>a.l);
      bool bear=(b.h>a.h && b.c<a.h);
      if(bull && !bear) AddSetup(1,2,a,b,b,tServer,nyEnd);
      if(bear && !bull) AddSetup(-1,2,a,b,b,tServer,nyEnd);
     }
   if(n>=3)
     {
      SCandle a=g_htf[n-3];
      SCandle b=g_htf[n-2];
      SCandle c=g_htf[n-1];
      double body=MathAbs(c.c-c.o);
      double rng=c.h-c.l;
      bool strong=(rng>0 && body>=0.5*rng);
      // nến 2 đóng ngoài biên nến 1 nên phải chờ nến 3 đóng mạnh ngược lại
      if(b.l<a.l && b.c<=a.l && c.l>=b.l && strong && c.c>c.o && c.c>MathMax(b.o,b.c) && c.c>a.l)
         AddSetup(1,3,a,b,c,tServer,nyEnd);
      if(b.h>a.h && b.c>=a.h && c.h<=b.h && strong && c.c<c.o && c.c<MathMin(b.o,b.c) && c.c<a.h)
         AddSetup(-1,3,a,b,c,tServer,nyEnd);
     }
  }

//+------------------------------------------------------------------+
//| GHÉP NẾN KHUNG LỚN THEO GIỜ NEW YORK                              |
//+------------------------------------------------------------------+
void PushCandle(SCandle &arr[],int &n,SCandle &c)
  {
   if(n>=400)
     {
      for(int i=0;i<n-200;i++) arr[i]=arr[i+200];
      n-=200;
     }
   ArrayResize(arr,n+1,512);
   arr[n]=c;
   n++;
  }

void StartCandle(SCandle &c,long key,SBar &b)
  { c.key=key; c.ny=b.ny; c.o=b.o; c.h=b.h; c.l=b.l; c.c=b.c; }

void GrowCandle(SCandle &c,SBar &b)
  { c.h=MathMax(c.h,b.h); c.l=MathMin(c.l,b.l); c.c=b.c; }

void OnHTFClosed(datetime tServer,datetime nyEnd)
  {
   SCandle c=g_htf[g_nHtf-1];
   for(int i=0;i<g_nSet;i++)
     {
      g_set[i].htfPassed++;
      if(!g_set[i].c3Known) { g_set[i].c3c=c.c; g_set[i].c3Known=true; }
      if(g_set[i].state==ST_OPEN) g_set[i].heldHTF++;
     }
   DetectSetups(tServer,nyEnd);
  }

void FeedBar(MqlRates &r)
  {
   SBar b;
   b.t=r.time; b.ny=ToNY(r.time); b.o=r.open; b.h=r.high; b.l=r.low; b.c=r.close; b.v=(double)r.tick_volume;
   long kH=HtfKey(b.ny);
   long kB=BiasKey(b.ny);
   long kW=WeekKey(b.ny);
   // nến khung lớn cũ chưa đóng do thiếu nến cuối (giờ nghỉ, cuối tuần)
   if(g_hasW && kW!=g_curW.key) { PushCandle(g_week,g_nWeek,g_curW); g_hasW=false; }
   if(g_hasB && kB!=g_curB.key) { PushCandle(g_bias,g_nBias,g_curB); g_hasB=false; UpdateBias(); }
   if(g_hasH && kH!=g_curH.key) { PushCandle(g_htf,g_nHtf,g_curH);  g_hasH=false; OnHTFClosed(b.t,b.ny); }

   if(g_nBars>=4000)
     {
      for(int i=0;i<g_nBars-2000;i++) g_bars[i]=g_bars[i+2000];
      g_nBars-=2000;
     }
   ArrayResize(g_bars,g_nBars+1,4096);
   g_bars[g_nBars]=b;
   g_nBars++;
   double tr=b.h-b.l;
   if(g_atr<=0) g_atr=tr;
   else g_atr+=(tr-g_atr)/14.0;

   if(g_hasW) GrowCandle(g_curW,b); else { StartCandle(g_curW,kW,b); g_hasW=true; }
   if(g_hasB) GrowCandle(g_curB,b); else { StartCandle(g_curB,kB,b); g_hasB=true; }
   if(g_hasH) GrowCandle(g_curH,b); else { StartCandle(g_curH,kH,b); g_hasH=true; }

   int m=MinuteOfDay(b.ny);
   if(m>=1200)
     {
      long dk=DayKey(b.ny);
      if(g_asiaDay!=dk) { g_asiaDay=dk; g_asiaH=b.h; g_asiaL=b.l; }
      else { g_asiaH=MathMax(g_asiaH,b.h); g_asiaL=MathMin(g_asiaL,b.l); }
     }

   datetime nyEnd=(datetime)((long)b.ny+g_tfSec);
   if(WeekKey(nyEnd)!=kW) { PushCandle(g_week,g_nWeek,g_curW); g_hasW=false; }
   if(BiasKey(nyEnd)!=kB) { PushCandle(g_bias,g_nBias,g_curB); g_hasB=false; UpdateBias(); }
   if(HtfKey(nyEnd)!=kH)  { PushCandle(g_htf,g_nHtf,g_curH);  g_hasH=false; OnHTFClosed((datetime)((long)b.t+g_tfSec),nyEnd); }

   if(InpExit!=EXIT_METHOD && IsDayPair()) LiqFeed(b);
   SmcFeed(b,nyEnd);
   ProcessSetups(b,nyEnd);
   if(g_pair==PAIR_ICT_10H) IctFeed(b,nyEnd);
   if(IsDayPair()) { SessionFeed(b); CrtFeed(b,nyEnd); }
   if(g_pair==PAIR_ASIA)  AsiaFeed(b,nyEnd);
   if(g_pair==PAIR_NOISE) NoiseFeed(b,nyEnd);
   if(g_pair==PAIR_PREOPEN) PreFeed(b,nyEnd);
   if(g_pair==PAIR_SMC)     SmcSignal(nyEnd);
  }

//+------------------------------------------------------------------+
//| MÔ HÌNH ICT 10H                                                   |
//+------------------------------------------------------------------+
void IctReset(SIct &x)
  { x.bar=-1; x.ext=0; x.used=false; x.day=false; x.week=false; x.tkDay=false; x.tkWeek=false; }

bool NameHas(string list)
  {
   string n=_Symbol;
   StringToUpper(n);
   string k[];
   int c=StringSplit(list,',',k);
   for(int i=0;i<c;i++) if(StringFind(n,k[i])>=0) return(true);
   return(false);
  }
bool IsNas()     { return(NameHas("NAS,US100,USTEC,NDX,NQ")); }
bool IsUSIndex() { return(IsNas() || NameHas("US500,SPX,SP500")); }
bool IsGoldYen() { return(NameHas("XAU,GOLD,USDJPY")); }

// Mã mà mô hình đang chạy đã được kiểm chứng
bool IsTested()
  {
   if(g_pair==PAIR_ASIA)  return(IsGoldYen());
   if(g_pair==PAIR_FIX)   return(NameHas("USDJPY,EURJPY,GBPJPY"));
   if(g_pair==PAIR_SMC)   return(NameHas("XAU,GOLD") || IsUSIndex());
   if(g_pair==PAIR_NOISE || g_pair==PAIR_CRT_ABS || g_pair==PAIR_PREOPEN) return(IsNas());
   return(IsUSIndex());
  }

// Giá trên trục đã lật: với lệnh mua, mọi giá đổi dấu để dùng chung một thuật toán "quét đỉnh rồi bán"
double IH(int d,int i) { return(d<0?g_iH[i]:-g_iL[i]); }
double IL(int d,int i) { return(d<0?g_iL[i]:-g_iH[i]); }

void IctFeed(SBar &b,datetime nyEnd)
  {
   long dk=DayKey(b.ny);
   if(dk!=g_iDay)
     {
      if(g_iN>=100)                // phiên quá ngắn (ngày lễ) thì giữ mức của phiên trước đó
        {
         g_iPrevH=g_iH[0]; g_iPrevL=g_iL[0];
         for(int i=1;i<g_iN;i++) { g_iPrevH=MathMax(g_iPrevH,g_iH[i]); g_iPrevL=MathMin(g_iPrevL,g_iL[i]); }
        }
      g_iDay=dk; g_iN=0; g_iMid=0;
      IctReset(g_ictS); IctReset(g_ictB);
     }
   ArrayResize(g_iH,g_iN+1,600);
   ArrayResize(g_iL,g_iN+1,600);
   ArrayResize(g_iNy,g_iN+1,600);
   g_iH[g_iN]=b.h; g_iL[g_iN]=b.l; g_iNy[g_iN]=b.ny;
   g_iN++;
   if(g_iMid<=0 && MinuteOfDay(b.ny)<1080) g_iMid=b.o;
   if(g_iPrevH<=0) return;
   IctSide(-1,g_ictS,b,nyEnd);
   IctSide(1,g_ictB,b,nyEnd);
  }

void IctSide(int d,SIct &x,SBar &b,datetime nyEnd)
  {
   int j=g_iN-1;
   double hj=IH(d,j);
   double pDay=(d<0?g_iPrevH:-g_iPrevL);
   bool hit=false;
   bool hd=false;
   bool hw=false;
   if(!x.tkDay && hj>pDay) { x.tkDay=true; hit=true; hd=true; }
   if(g_nWeek>0 && !x.tkWeek)
     {
      double pWeek=(d<0?g_week[g_nWeek-1].h:-g_week[g_nWeek-1].l);
      if(hj>pWeek) { x.tkWeek=true; hit=true; hw=true; }
     }
   int maxBars=InpIctMaxAge*60/g_tfSec;
   if(hit)
     {
      if(x.bar<0 || x.used || j-x.bar>maxBars) { x.bar=-1; x.used=false; x.day=false; x.week=false; }
      if(hd) x.day=true;
      if(hw) x.week=true;
      if(x.bar<0 || hj>=x.ext) { x.bar=j; x.ext=hj; }
     }
   else if(x.bar>=0 && !x.used && hj>x.ext) { x.bar=j; x.ext=hj; }
   if(x.bar<0 || x.used || j<3 || j-x.bar>maxBars) return;
   int m=MinuteOfDay(nyEnd);
   if(m<g_ictA || m>=g_ictZ) return;

   // phá cấu trúc: thủng đáy nhỏ (3 nến) gần nhất nằm trước đỉnh quét
   int kh=x.bar;
   int p=-1;
   for(int k=kh-1;k>=1;k--)
      if(IL(d,k)<IL(d,k+1) && IL(d,k)<=IL(d,k-1)) { p=k; break; }
   if(p<0) return;
   bool brk=false;
   double lo=IL(d,kh);
   for(int k=kh;k<=j;k++)
     {
      if(IL(d,k)<IL(d,p)) brk=true;
      lo=MathMin(lo,IL(d,k));
     }
   if(!brk) return;

   // FVG trong nhịp phá, nằm ở nửa premium của nhịp và chưa bị lấp
   int g=-1;
   int q0=(kh+1>2?kh+1:2);
   for(int q=q0;q<=j;q++)
     {
      if(!(IL(d,q-2)>IH(d,q))) continue;
      if(IH(d,q)<(x.ext+lo)/2.0) continue;
      bool open=true;
      for(int z=q+1;z<=j;z++) if(IH(d,z)>IH(d,q)) { open=false; break; }
      if(open) g=q;
     }
   if(g<0) return;
   if(g_live && NewsBlocked()) return;        // đợi qua tin mạnh, nến sau xét lại
   x.used=true;
   if(!g_live) return;
   if(InpDirection==DIR_LONG && d<0)  return;
   if(InpDirection==DIR_SHORT && d>0) return;

   SSetup s;
   ResetSetup(s);
   s.dir=d; s.type=10; s.state=ST_READY;
   s.tCreated=TimeCurrent(); s.nyCreated=nyEnd;
   s.id=_Symbol+"-ICT10H-"+TimeToString(nyEnd,TIME_DATE|TIME_MINUTES)+(d>0?"-M":"-B");
   StringReplace(s.id," ","_");
   if(IsKnown(s.id)) return;
   s.c1h=g_iPrevH; s.c1l=g_iPrevL;                              // đỉnh/đáy phiên trước
   s.swing=(d<0?x.ext:-x.ext);                                 // điểm quét
   s.nySwing=g_iNy[kh];
   s.cisd=(d<0?IL(d,p):-IL(d,p));                              // mức cấu trúc bị phá
   s.nyCisd=g_iNy[j];
   s.leg0=(d<0?lo:-lo);
   s.c2h=(d<0?IL(d,g-2):-IH(d,g));                             // hai mép FVG
   s.c2l=(d<0?IH(d,g):-IL(d,g-2));
   s.c2o=g_iMid; s.c2c=b.c; s.refClose=b.c;
   s.fvg=true; s.cisdOk=true; s.cisdInC2=x.week;
   s.htfLevel=true;
   s.htfName=(x.day?(d<0?"đỉnh ngày trước":"đáy ngày trước"):"");
   if(x.week) s.htfName+=(x.day?" + ":"")+(d<0?"đỉnh tuần trước":"đáy tuần trước");
   s.bias=g_biasNow; s.biasRule=g_biasRule;
   s.session=SessionName(nyEnd);
   s.scored=true;
   PlanLevels(s);
   bool okMid=(d>0?s.entry<g_iMid:s.entry>g_iMid);
   bool okPrem=(d>0?s.entry<(g_iPrevH+g_iPrevL)/2.0:s.entry>(g_iPrevH+g_iPrevL)/2.0);
   MqlDateTime dt;
   TimeToStruct(nyEnd,dt);
   bool okDay=(StringFind(InpIctDays,IntegerToString(dt.day_of_week))>=0);
   s.discount=(okMid && okPrem && okDay);
   s.score=40+(okMid?20:0)+(okPrem?20:0)+(okDay?20:0);
   ArrayResize(g_set,g_nSet+1,64);
   g_set[g_nSet]=s;
   g_nSet++;
   int i=g_nSet-1;
   string why="";
   if(InpIctMidnight && !okMid)       why=(d>0?"giá đang trên giá mở cửa nửa đêm":"giá đang dưới giá mở cửa nửa đêm");
   else if(InpIctPremium && !okPrem)  why=(d>0?"giá ở nửa trên biên độ ngày trước":"giá ở nửa dưới biên độ ngày trước");
   else if(!okDay)                    why="ngoài ngày vào lệnh";
   if(why=="") why=DayFilters(g_set[i]);
   if(why!="") Skip(i,why);
   else        Execute(i);
  }

//+------------------------------------------------------------------+
//| PHẦN CHUNG CHO MÔ HÌNH TRONG NGÀY                                 |
//+------------------------------------------------------------------+
// Ngưỡng số nến được đo trên M3; đổi sang khung đang chạy
int MB(int m3) { return(m3*180/g_tfSec); }

bool MarketEntry(SSetup &s) { return(s.type>=10 || InpEntry==ENTRY_MARKET); }

bool IsDayExit(datetime ny)
  {
   if(!IsDayPair() || g_pair==PAIR_FIX) return(false);     // giờ chốt Tokyo có giờ đóng riêng
   int m=MinuteOfDay(ny);
   return(m>=g_dayOut && m<1080);
  }

// Ngày lễ Mỹ đóng cửa sớm: không có giá lúc 15:55 nên lệnh còn treo; đóng ở giá đầu tiên của phiên sau
bool OldSession()
  {
   if(!IsDayPair() || g_pair==PAIR_FIX) return(false);
   long dk=DayKey(ToNY(TimeCurrent()));
   for(int i=0;i<g_nSet;i++)
      if(g_set[i].state==ST_OPEN && DayKey(ToNY(g_set[i].tOpen))!=dk) return(true);
   return(false);
  }

string DayFilters(SSetup &s)
  {
   if(InpTestedOnly && !IsTested()) return("mã chưa kiểm chứng cho mô hình này, chỉ theo dõi ảo");
   if(s.risk>0 && InpMaxCostR>0 && SpreadNow()>InpMaxCostR*s.risk) return("spread quá lớn so với SL");
   int left=SessionLeft();
   if(left==-1) return("sàn đang đóng cửa theo lịch phiên");
   if(InpSessionExit && g_pair!=PAIR_FIX && left>=0 && left<1800) return("sàn sắp đóng cửa sớm");
   return(CheckFilters(s));
  }

void DayModelReset()
  {
   g_ssDay=0; g_ssN=0; g_ssH=0; g_ssL=0; g_ssCnt=0;
   g_asH=0; g_asL=0; g_asN=0; g_asArm=false; g_asUsed=false;
   for(int i=0;i<13;i++) g_nzCnt[i]=0;
   g_nzOpen=0; g_nzPc=0; g_nzLast=0; g_nzSum=0; g_nzTn=0; g_nzDone=false;
   g_nzMark=0; g_nzClose=0; g_nzUp=0; g_nzDn=0; g_nzTwap=0;
   g_pmH=0; g_pmL=0; g_pmN=0; g_pmArm=false; g_pmUsed=false; g_pmNH=0; g_pmNL=0;
   g_fxBuy=0; g_fxSell=0; g_fxDay=-1; g_fxNum=0;
   SmcReset();
   LiqReset();
   CrtResetAll();
  }

// Biên độ ngày trung bình của 14 phiên gần nhất
double DayATR()
  {
   if(g_ssCnt<14) return(0);
   double x=0;
   for(int i=0;i<14;i++) x+=g_ssRange[i];
   return(x/14.0);
  }

// Theo dõi biên độ từng phiên 18:00-17:00 New York; sang phiên mới thì xóa trạng thái trong ngày
void SessionFeed(SBar &b)
  {
   long dk=DayKey(b.ny);
   if(dk!=g_ssDay)
     {
      if(g_ssN>=MB(100) && (g_pair!=PAIR_NOISE || g_nzOpen>0)) { g_ssRange[g_ssCnt%14]=g_ssH-g_ssL; g_ssCnt++; }
      if(g_nzOpen>0 && g_nzLast>0) g_nzPc=g_nzLast;
      if(g_ssN>0) { g_ssPH=g_ssH; g_ssPL=g_ssL; }
      g_ssDay=dk; g_ssN=0; g_ssH=b.h; g_ssL=b.l;
      g_asH=0; g_asL=0; g_asN=0; g_asArm=false; g_asUsed=false;
      g_nzOpen=0; g_nzLast=0; g_nzSum=0; g_nzTn=0; g_nzDone=false;
      g_pmH=0; g_pmL=0; g_pmN=0; g_pmArm=false; g_pmUsed=false;
     }
   g_ssN++;
   g_ssH=MathMax(g_ssH,b.h);
   g_ssL=MathMin(g_ssL,b.l);
  }

//+------------------------------------------------------------------+
//| BẢN ĐỒ THANH KHOẢN                                                |
//| Lệnh dừng của người khác nằm sau đỉnh/đáy chưa bị quét: đỉnh/đáy  |
//| ngày, đỉnh/đáy tuần, swing H1. Đó là nơi giá hay tìm tới          |
//| (ICT: draw on liquidity; SMC: buy-side / sell-side liquidity).    |
//+------------------------------------------------------------------+
void LiqReset()
  {
   g_lqNd=0; g_lqKey=0; g_lqN=0; g_lqH=0; g_lqL=0;
   g_lqNh=0; g_lqHK=0; g_lqCH=0; g_lqCL=0;
  }

void LiqPushHour()
  {
   if(g_lqHK==0) return;
   if(g_lqNh>=2000)
     {
      for(int i=0;i<1000;i++) { g_lqHH[i]=g_lqHH[i+1000]; g_lqHL[i]=g_lqHL[i+1000]; g_lqHT[i]=g_lqHT[i+1000]; }
      g_lqNh-=1000;
     }
   ArrayResize(g_lqHH,g_lqNh+1,2048); ArrayResize(g_lqHL,g_lqNh+1,2048); ArrayResize(g_lqHT,g_lqNh+1,2048);
   g_lqHH[g_lqNh]=g_lqCH; g_lqHL[g_lqNh]=g_lqCL; g_lqHT[g_lqNh]=g_lqHK*3600;
   g_lqNh++;
   g_lqHK=0;
  }

void LiqFeed(SBar &b)
  {
   long dk=DayKey(b.ny);
   if(dk!=g_lqKey)
     {
      if(g_lqN>0)
        {
         if(g_lqNd>=1000)
           {
            for(int i=0;i<500;i++) { g_lqDH[i]=g_lqDH[i+500]; g_lqDL[i]=g_lqDL[i+500]; g_lqDK[i]=g_lqDK[i+500]; }
            g_lqNd-=500;
           }
         ArrayResize(g_lqDH,g_lqNd+1,1024); ArrayResize(g_lqDL,g_lqNd+1,1024); ArrayResize(g_lqDK,g_lqNd+1,1024);
         g_lqDH[g_lqNd]=g_lqH; g_lqDL[g_lqNd]=g_lqL; g_lqDK[g_lqNd]=(g_lqN*g_tfSec>=300*60?g_lqKey:-g_lqKey);   // phiên quá ngắn (lễ, thiếu dữ liệu): khóa âm, chỉ dùng để biết mức cũ đã bị quét, không lấy làm mốc
         g_lqNd++;
        }
      g_lqKey=dk; g_lqN=0; g_lqH=b.h; g_lqL=b.l;
     }
   g_lqN++;
   g_lqH=MathMax(g_lqH,b.h);
   g_lqL=MathMin(g_lqL,b.l);
   long hk=(long)b.t/3600;
   if(g_lqHK!=0 && hk!=g_lqHK) LiqPushHour();
   if(g_lqHK==0) { g_lqHK=hk; g_lqCH=b.h; g_lqCL=b.l; }
   else          { g_lqCH=MathMax(g_lqCH,b.h); g_lqCL=MathMin(g_lqCL,b.l); }
   if(((long)b.t+g_tfSec)/3600!=hk) LiqPushHour();
  }

long LiqWeek(long key) { return(((key<0?-key:key)+3)/7); }

// Tên ngày của một phiên (phiên 18:00 hôm trước tới 17:00 hôm sau, giờ New York)
string LiqDate(long key)
  {
   string x=TStr((datetime)(key*86400));                          // YYYY.MM.DD HH:MI
   return(StringSubstr(x,8,2)+"/"+StringSubstr(x,5,2));
  }

// Các mức chưa bị quét ở phía lệnh, xếp từ gần tới xa. Trả về số mức
int LiqPools(int d,double entry,double &lv[],string &nm[])
  {
   int n=0;
   ArrayResize(lv,0,128); ArrayResize(nm,0,128);
   double top=d*entry;                                            // mua: tìm đỉnh, bán: tìm đáy (đổi dấu để dùng chung)
   if(g_lqN>0) top=MathMax(top,d>0?g_lqH:-g_lqL);
   long wkNow=LiqWeek(g_lqKey);
   double run=top;
   int from=MathMax(g_lqNd-InpLiqDays,0);
   for(int i=g_lqNd-1;i>=from;i--)
     {
      double x=(d>0?g_lqDH[i]:-g_lqDL[i]);
      if(x<=run) continue;
      run=x;
      if(g_lqDK[i]<0) continue;
      long wk=LiqWeek(g_lqDK[i]);
      bool week=(wk!=wkNow);
      for(int j=i-1;week && j>=from && LiqWeek(g_lqDK[j])==wk; j--) if((d>0?g_lqDH[j]:-g_lqDL[j])>x) week=false;
      ArrayResize(lv,n+1,128); ArrayResize(nm,n+1,128);
      lv[n]=x; nm[n]=(d>0?"đỉnh ":"đáy ")+(week?"tuần (":"ngày ")+LiqDate(g_lqDK[i])+(week?")":"");
      n++;
     }
   int a=MathMax(g_lqNh-InpLiqH1,0);
   double suf=top;                                                // đỉnh cao nhất của các nến H1 về sau
   for(int i=g_lqNh-1;i>=a && InpLiqH1>8;i--)
     {
      double x=(d>0?g_lqHH[i]:-g_lqHL[i]);
      if(x>suf && i>=a+3 && i<=g_lqNh-4)
        {
         bool sw=true;
         for(int k=1;sw && k<=3;k++)
           {
            double l=(d>0?g_lqHH[i-k]:-g_lqHL[i-k]), r=(d>0?g_lqHH[i+k]:-g_lqHL[i+k]);
            if(l>=x || r>x) sw=false;
           }
         bool dup=false;
         for(int k=0;sw && k<n;k++) if(MathAbs(lv[k]-x)<_Point*0.5) dup=true;
         if(sw && !dup)
           {
            datetime ny=ToNY((datetime)g_lqHT[i]);
            ArrayResize(lv,n+1,128); ArrayResize(nm,n+1,128);
            lv[n]=x; nm[n]=(d>0?"đỉnh H1 ":"đáy H1 ")+StringSubstr(TStr(ny),11,5)+" ngày "+StringSubstr(TStr(ny),8,2)+"/"+StringSubstr(TStr(ny),5,2);
            n++;
           }
        }
      suf=MathMax(suf,x);
     }
   for(int i=1;i<n;i++)                                           // sắp từ gần tới xa
     {
      double x=lv[i]; string t=nm[i]; int j=i-1;
      while(j>=0 && lv[j]>x) { lv[j+1]=lv[j]; nm[j+1]=nm[j]; j--; }
      lv[j+1]=x; nm[j+1]=t;
     }
   for(int i=0;i<n;i++) lv[i]*=d;
   return(n);
  }

// TP ở vùng thanh khoản: vùng xa nhất còn trong tầm một ngày; không có thì vùng gần nhất ngoài tầm đó; 0 = phía trước không còn vùng nào
double LiqTarget(SSetup &s,string &name,string &map)
  {
   double lv[];
   string nm[];
   int n=LiqPools(s.dir,s.entry,lv,nm);
   double atr=DayATR();
   double base=(s.dir>0?(g_lqN>0?MathMin(g_lqL,s.entry):s.entry):(g_lqN>0?MathMax(g_lqH,s.entry):s.entry));
   int pick=-1;
   bool reached=false;
   map="";
   for(int i=0;i<n;i++)
     {
      double r=s.dir*(lv[i]-s.entry)/s.risk;
      if(i<6) map+=(map==""?"":"; ")+nm[i]+" "+P(lv[i])+" ("+DoubleToString(r,1)+"R)";
      if(r<InpLiqMinR) continue;
      bool inDay=(atr>0 && s.dir*(lv[i]-(base+s.dir*InpLiqMaxADR*atr))<=0);
      if(inDay) { pick=i; reached=true; }
      else if(pick<0) pick=i;
     }
   if(n>6) map+="; còn "+IntegerToString(n-6)+" vùng xa hơn";
   if(pick<0) return(0);
   name="thanh khoản "+nm[pick]+" chưa bị quét"+(reached?"":", ngoài tầm một ngày");
   return(lv[pick]);
  }

// Thêm setup của mô hình trong ngày rồi quyết định vào lệnh hoặc bỏ qua
void DayDecide(SSetup &s,string why)
  {
   ArrayResize(g_set,g_nSet+1,64);
   g_set[g_nSet]=s;
   g_nSet++;
   int i=g_nSet-1;
   if(why=="") why=DayFilters(g_set[i]);
   if(why!="") Skip(i,why);
   else        Execute(i);
  }

void DaySetup(SSetup &s,int d,int type,datetime ny)
  {
   ResetSetup(s);
   s.dir=d; s.type=type; s.state=ST_READY;
   s.tCreated=TimeCurrent(); s.nyCreated=ny;
   s.id=_Symbol+"-"+PairName()+"-"+TimeToString(ny,TIME_DATE|TIME_MINUTES)+(d>0?"-M":"-B");
   StringReplace(s.id," ","_");
   s.bias=g_biasNow; s.biasRule=g_biasRule;
   s.session=SessionName(ny);
   s.scored=true;
  }

// Nhật ký đã có phân tích của mô hình này trong ngày New York đó chưa
bool KnownToday(datetime ny)
  {
   string pre=_Symbol+"-"+PairName()+"-"+TimeToString(ny,TIME_DATE);
   for(int i=g_nKnown-1;i>=0 && i>g_nKnown-50;i--)
      if(StringFind(g_known[i],pre)==0) return(true);
   return(false);
  }

//+------------------------------------------------------------------+
//| CRT + ABS (Candle Range Theory và hấp thụ khối lượng)            |
//|  CRT: nến 1 tạo vùng, nến 2 quét một phía rồi đóng lại trong vùng |
//|       (+1 quét đáy, -1 quét đỉnh). Đóng ra ngoài vùng = phá tiếp. |
//|  ABS: nến M15 tạo điểm quét có khối lượng tick >= InpAbsVol lần   |
//|       trung bình 20 nến trước nhưng đóng ở nửa ngược với cú quét. |
//+------------------------------------------------------------------+
void CrtReset(SCrt &x)
  {
   x.key=0; x.has=false; x.n=0; x.o=0; x.h=0; x.l=0; x.c=0; x.cnt=0; x.ph=0; x.pl=0; x.pn=0; x.crt=0; x.brk=0;
   x.h1=0; x.l1=0; x.ch=0; x.cl=0; x.cc=0;
  }

void CrtResetAll()
  {
   CrtReset(g_cD1); CrtReset(g_cH4); CrtReset(g_cH1);
   g_vKey=0; g_vHas=false; g_vCnt=0; g_vV=0; g_vD=0; g_vO=0; g_vH=0; g_vL=0; g_vC=0;
   g_abRatio=0; g_abPos=0.5; g_abDelta=0;
   g_loR=0; g_loP=0; g_hiR=0; g_hiP=0; g_xH=0; g_xL=0; g_xHas=false;
   g_ssPH=0; g_ssPL=0;
  }

// Đóng một nến: so với nến hợp lệ liền trước rồi thành nến tham chiếu cho lần sau
void CrtClose(SCrt &x,int minBars)
  {
   if(!x.has) return;
   x.has=false;
   if(x.n<minBars) return;                       // phiên lễ quá ngắn thì bỏ, giữ nguyên trạng thái cũ
   x.crt=0; x.brk=0;
   if(x.cnt>0)
     {
      bool up=(x.h>x.ph), dn=(x.l<x.pl);
      if(x.c>x.ph)      x.brk=1;
      else if(x.c<x.pl) x.brk=-1;
      else if(dn && !up && x.c>x.pl) x.crt=1;
      else if(up && !dn && x.c<x.ph) x.crt=-1;
     }
   x.h1=x.ph; x.l1=x.pl;                         // vùng của nến 1
   x.ch=x.h;  x.cl=x.l; x.cc=x.c;                // nến 2 vừa đóng
   x.ph=x.h;  x.pl=x.l; x.pn=x.n; x.cnt++;
  }

void CrtGrow(SCrt &x,long key,SBar &b)
  {
   if(!x.has) { x.has=true; x.key=key; x.n=0; x.o=b.o; x.h=b.h; x.l=b.l; }
   x.h=MathMax(x.h,b.h); x.l=MathMin(x.l,b.l); x.c=b.c; x.n++;
  }

long H4Key(datetime ny) { return(((long)ny-61200)/14400); }   // nến H4 tính từ 17:00 New York: 17, 21, 1, 5, 9, 13

// Đóng nến M15: đo khối lượng so với trung bình và vị trí đóng cửa
void AbsClose()
  {
   if(!g_vHas) return;
   g_vHas=false;
   double avg=0;
   if(g_vCnt>=20) { for(int i=0;i<20;i++) avg+=g_vRing[i]; avg/=20.0; }
   g_abRatio=(avg>0?g_vV/avg:0);
   g_abPos=(g_vH>g_vL?(g_vC-g_vL)/(g_vH-g_vL):0.5);
   g_abDelta=(g_vV>0?g_vD/g_vV:0);
   g_vRing[g_vCnt%20]=g_vV;
   g_vCnt++;
   // nến M15 nào tạo đáy / đỉnh của nến H1 đang chạy
   if(!g_xHas || g_vL<g_xL) { g_loR=g_abRatio; g_loP=g_abPos; }
   if(!g_xHas || g_vH>g_xH) { g_hiR=g_abRatio; g_hiP=1.0-g_abPos; }
   if(!g_xHas) { g_xH=g_vH; g_xL=g_vL; g_xHas=true; }
   else { g_xH=MathMax(g_xH,g_vH); g_xL=MathMin(g_xL,g_vL); }
  }

// Hấp thụ ở nến M15 vừa đóng: +1 bên bán bị hấp thụ, -1 bên mua bị hấp thụ, 0 không có
int AbsNow()
  {
   if(g_abRatio<InpAbsVol) return(0);
   if(g_abDelta<0 && g_abPos>=0.5) return(1);
   if(g_abDelta>0 && g_abPos<=0.5) return(-1);
   return(0);
  }

void CrtFeed(SBar &b,datetime nyEnd)
  {
   long k15=(long)b.ny/900, k1=(long)b.ny/3600, k4=H4Key(b.ny), kd=DayKey(b.ny);
   // nến cũ chưa đóng do thiếu nến cuối
   if(g_vHas && g_vKey!=k15) AbsClose();
   if(g_cH1.has && g_cH1.key!=k1) { CrtClose(g_cH1,1); g_xHas=false; }
   if(g_cH4.has && g_cH4.key!=k4) CrtClose(g_cH4,MB(32));
   if(g_cD1.has && g_cD1.key!=kd) CrtClose(g_cD1,MB(192));
   if(!g_vHas) { g_vHas=true; g_vKey=k15; g_vV=0; g_vD=0; g_vO=b.o; g_vH=b.h; g_vL=b.l; }
   g_vH=MathMax(g_vH,b.h); g_vL=MathMin(g_vL,b.l); g_vC=b.c;
   g_vV+=b.v;
   if(b.c>b.o) g_vD+=b.v;
   if(b.c<b.o) g_vD-=b.v;
   CrtGrow(g_cH1,k1,b); CrtGrow(g_cH4,k4,b); CrtGrow(g_cD1,kd,b);
   // đóng đúng giờ
   if((long)nyEnd/900!=k15) AbsClose();
   if(H4Key(nyEnd)!=k4) CrtClose(g_cH4,MB(32));
   if((long)nyEnd/3600!=k1)
     {
      int n1=g_cH1.pn;                            // số nến M3 của nến 1
      CrtClose(g_cH1,1);
      if(g_pair==PAIR_CRT_ABS && g_live && n1>=MB(10)) CrtSignal(nyEnd);
      g_xHas=false;
     }
  }

string CrtWord(SCrt &x)
  {
   if(x.crt>0) return("quét đáy rồi đóng lại trong vùng (tăng)");
   if(x.crt<0) return("quét đỉnh rồi đóng lại trong vùng (giảm)");
   if(x.brk>0) return("đóng trên đỉnh nến trước (tăng)");
   if(x.brk<0) return("đóng dưới đáy nến trước (giảm)");
   return("không quét, không phá");
  }
string CrtCode(SCrt &x) { return(x.crt!=0?(x.crt>0?"CRT+":"CRT-"):(x.brk!=0?(x.brk>0?"PHA+":"PHA-"):"0")); }

// Trạng thái CRT+ABS lúc phân tích, ghi vào cột cuối của tệp dữ liệu để thống kê về sau
string CrtCsv()
  {
   int a=AbsNow();
   return("D1="+CrtCode(g_cD1)+",H4="+CrtCode(g_cH4)+",H1="+CrtCode(g_cH1)+",KL="+DoubleToString(g_abRatio,2)+",ABS="+(a>0?"+":(a<0?"-":"0")));
  }

string CrtText(int dir)
  {
   int a=AbsNow();
   return("CRT D1: "+CrtWord(g_cD1)+"; H4: "+CrtWord(g_cH4)+"; H1: "+CrtWord(g_cH1)+". Nến M15 vừa đóng: khối lượng "+DoubleToString(g_abRatio,1)+" lần trung bình, "
          +(a==0?"không có hấp thụ":(a==dir?"có hấp thụ ủng hộ lệnh":"có hấp thụ chống lệnh")));
  }

// Cú phá vùng Á trên vàng đi ngược nến D1 đã đóng phá vùng
bool AgainstD1(int dir) { return(InpGoldD1!=D1_OFF && NameHas("XAU,GOLD") && g_cD1.brk!=0 && g_cD1.brk!=dir); }
string D1Tag(int dir)   { return(g_cD1.brk==0?"D1TRONG":(g_cD1.brk==dir?"D1THUAN":"D1NGUOC")); }

//+------------------------------------------------------------------+
//| MÔ HÌNH CRT + ABS (NAS100, mặc định chỉ chạy ảo)                 |
//+------------------------------------------------------------------+
void CrtSignal(datetime ny)
  {
   int d=g_cH1.crt;
   if(d==0) return;
   int m=MinuteOfDay(ny);
   if(m>=g_dayOut-10 && m<1080) return;           // không vào sát giờ đóng và lúc nghỉ 17:00-18:00
   double ext=(d>0?g_cH1.cl:g_cH1.ch);
   double ratio=(d>0?g_loR:g_hiR), pos=(d>0?g_loP:g_hiP);
   if(ratio<InpAbsVol || pos<0.5) return;                                              // không có hấp thụ
   if(g_ssPH<=0 || !(d>0?ext<=g_ssPL:ext>=g_ssPH)) return;                              // không quét đỉnh/đáy phiên trước
   if(g_cD1.brk==-d) return;                                                            // ngược nến D1 đã đóng phá vùng
   if((InpDirection==DIR_LONG && d<0) || (InpDirection==DIR_SHORT && d>0)) return;
   SSetup s;
   DaySetup(s,d,13,ny);
   if(IsKnown(s.id)) return;
   s.c1h=g_cH1.h1; s.c1l=g_cH1.l1;                // vùng của nến 1
   s.c2h=g_cH1.ch; s.c2l=g_cH1.cl; s.c2c=g_cH1.cc;
   s.c2o=ratio;                                   // khối lượng so với trung bình
   s.cisd=(d>0?g_ssPL:g_ssPH);                    // đỉnh/đáy phiên trước bị quét
   s.swing=ext; s.refClose=s.c2c;
   s.ctx=D1Tag(d);
   s.htfName=(d>0?"đáy phiên trước":"đỉnh phiên trước");
   PlanLevels(s);
   DayDecide(s,!InpCrtReal?"CRT+ABS đang chạy thử, chỉ theo dõi ảo":(NewsBlocked()?"trúng lúc tin mạnh":""));
  }

//+------------------------------------------------------------------+
//| MÔ HÌNH PHÁ VÙNG Á                                                |
//+------------------------------------------------------------------+
void AsiaFeed(SBar &b,datetime nyEnd)
  {
   int m=Rel(MinuteOfDay(b.ny));
   if(m>=g_asA && m<g_asZ)
     {
      if(g_asN==0) { g_asH=b.h; g_asL=b.l; }
      g_asH=MathMax(g_asH,b.h);
      g_asL=MathMin(g_asL,b.l);
      g_asN++;
     }
   // cần đủ 70% số nến của vùng, tránh ngày lễ và lúc mất dữ liệu
   if(!g_asArm && Rel(MinuteOfDay(nyEnd))>=g_asZ && DayKey(nyEnd)==g_ssDay && g_asN*g_tfSec>=(g_asZ-g_asA)*60*0.7 && g_asH>g_asL) g_asArm=true;
   // vùng đã bị phá trong lúc EA không chạy: coi như lỡ, không đuổi giá
   if(m>=g_asZ && g_asN>0 && (b.h>g_asH || b.l<g_asL)) g_asUsed=true;
  }

// Lúc gắn EA: nến đang chạy đã phá vùng thì cũng coi như lỡ
void AsiaCheckNow(datetime cur)
  {
   MqlRates r[];
   ArraySetAsSeries(r,false);
   if(CopyRates(_Symbol,g_tf,cur,cur,r)<1 || !g_asArm) return;
   if(DayKey(ToNY(r[0].time))==g_ssDay && (r[0].high>g_asH || r[0].low<g_asL)) g_asUsed=true;
  }

void AsiaTick()
  {
   if(!g_asArm || g_asUsed) return;
   datetime ny=ToNY(TimeCurrent());
   if(DayKey(ny)!=g_ssDay || Rel(MinuteOfDay(ny))>=g_asLast) return;
   double bid=SymbolInfoDouble(_Symbol,SYMBOL_BID);
   int d=(bid>g_asH?1:(bid<g_asL?-1:0));
   if(d==0) return;
   g_asUsed=true;
   if((InpDirection==DIR_LONG && d<0) || (InpDirection==DIR_SHORT && d>0) || KnownToday(ny)) return;
   SSetup s;
   DaySetup(s,d,11,ny);
   if(MinuteOfDay(ny)<120) s.session="SAU_NUA_DEM";
   s.c1h=g_asH; s.c1l=g_asL;                    // vùng Á
   s.cisd=(d>0?g_asH:g_asL);                    // mức bị phá
   s.swing=(d>0?g_asL:g_asH);                   // phía đối diện = SL
   s.c2h=DayATR();                              // biên độ ngày trung bình
   s.c2c=bid; s.refClose=bid;
   s.htfName=(d>0?"đỉnh vùng Á":"đáy vùng Á");
   s.ctx=D1Tag(d);
   PlanLevels(s);
   string why=(NewsBlocked()?"cú phá trúng lúc tin mạnh":"");
   if(why=="" && AgainstD1(d))
     {
      if(InpGoldD1==D1_SKIP) why="ngược nến D1 đã đóng phá vùng";
      else                   s.riskMul=0.5;
     }
   DayDecide(s,why);
  }

//+------------------------------------------------------------------+
//| MÔ HÌNH VÙNG NHIỄU                                                |
//+------------------------------------------------------------------+
// Giá còn giữ được phía ngoài biên và đúng phía giá trung bình trong ngày không
bool NoiseHold(int d,double c)
  {
   if(InpExit==EXIT_LIQ_HOLD) return(true);                       // đặt rồi để yên: không thoát khi giá quay lại vùng
   return(d>0?c>=MathMax(g_nzUp,g_nzTwap):c<=MathMin(g_nzDn,g_nzTwap));
  }

void NoiseFeed(SBar &b,datetime nyEnd)
  {
   int m=MinuteOfDay(b.ny);
   if(m<570 || m>=960) return;
   if(m==570) g_nzOpen=b.o;
   if(g_nzOpen<=0) return;
   g_nzSum+=(b.h+b.l+b.c)/3.0;
   g_nzTn++;
   g_nzLast=b.c;
   int me=MinuteOfDay(nyEnd);
   if(me%30!=0 || me<600) return;
   int k=(me-600)/30;                           // mốc 10:00, 10:30 ... 16:00
   double atr=DayATR();
   if(g_nzCnt[k]>=14 && g_nzPc>0 && atr>0 && me<g_dayOut-10)
     {
      double sg=0;
      for(int i=0;i<14;i++) sg+=g_nzAbs[k*14+i];
      sg/=14.0;
      g_nzUp=MathMax(g_nzOpen,g_nzPc)*(1.0+sg);
      g_nzDn=MathMin(g_nzOpen,g_nzPc)*(1.0-sg);
      g_nzTwap=g_nzSum/g_nzTn;
      g_nzMark=nyEnd; g_nzClose=b.c;
      // lệnh đang mở (thật và ảo): quay lại trong vùng thì thoát
      for(int i=0;i<g_nSet;i++)
        {
         if(g_set[i].type!=12 || NoiseHold(g_set[i].dir,b.c)) continue;
         if(g_set[i].state==ST_OPEN && g_live) { CloseAll("quay lại vùng nhiễu"); ManageOpen(); }
         else if(g_set[i].shState==SH_OPEN && b.t>=g_set[i].shOpen)
           {
            double risk=MathAbs(g_set[i].shEntry-g_set[i].shSL);
            double px=(g_set[i].dir>0?b.c:b.c+SpreadNow());
            g_set[i].shState=SH_DONE;
            if(risk>0) Finish(i,false,g_set[i].dir*(px-g_set[i].shEntry)/risk,g_set[i].shEntry,px,g_set[i].shOpen,"quay lại vùng nhiễu",g_set[i].shMfe,g_set[i].shMae);
           }
        }
      int d=(b.c>MathMax(g_nzUp,g_nzTwap)?1:(b.c<MathMin(g_nzDn,g_nzTwap)?-1:0));
      if(d!=0 && !g_nzDone && !(g_live && NewsBlocked()))     // trúng tin mạnh thì đợi mốc 30 phút sau
        {
         g_nzDone=true;
         if(g_live && !(InpDirection==DIR_LONG && d<0) && !(InpDirection==DIR_SHORT && d>0) && !KnownToday(nyEnd))
           {
            SSetup s;
            DaySetup(s,d,12,nyEnd);
            s.c1h=g_nzUp; s.c1l=g_nzDn;         // hai biên
            s.c2o=g_nzOpen; s.leg0=g_nzPc; s.c2l=g_nzTwap;
            s.c2h=atr;
            s.cisd=(d>0?g_nzUp:g_nzDn);
            s.swing=s.cisd;
            s.c2c=b.c; s.refClose=b.c;
            s.discount=(d>0?g_nzOpen>=g_nzPc:g_nzOpen<=g_nzPc);
            s.htfName=(d>0?"biên trên":"biên dưới");
            PlanLevels(s);
            DayDecide(s,InpNoiseGap && !s.discount?"ngược khoảng trống mở cửa":"");
           }
        }
     }
   g_nzAbs[k*14+g_nzCnt[k]%14]=MathAbs(b.c/g_nzOpen-1.0);
   g_nzCnt[k]++;
  }

// Khởi động lại giữa phiên: mốc 30 phút gần nhất đã báo thoát mà vị thế vẫn còn thì đóng
void NoiseRecheck()
  {
   for(int i=0;i<g_nSet;i++)
      if(g_set[i].state==ST_OPEN && g_nzMark>ToNY(g_set[i].tOpen) && DayKey(g_nzMark)==DayKey(ToNY(TimeCurrent())) && !NoiseHold(g_set[i].dir,g_nzClose))
        { CloseAll("quay lại vùng nhiễu"); ManageOpen(); return; }
  }

//+------------------------------------------------------------------+
//| MÔ HÌNH PHÁ VÙNG TRƯỚC GIỜ MỞ CỬA (NAS100, khung M1)             |
//+------------------------------------------------------------------+
void PreFeed(SBar &b,datetime nyEnd)
  {
   int m=MinuteOfDay(b.ny);
   int me=MinuteOfDay(nyEnd);
   if(m>=g_pmA && m<g_pmZ)
     {
      if(g_pmN==0) { g_pmH=b.h; g_pmL=b.l; }
      g_pmH=MathMax(g_pmH,b.h);
      g_pmL=MathMin(g_pmL,b.l);
      g_pmN++;
     }
   if(!g_pmArm && me>=g_pmZ && me<g_pmLast && g_pmN*g_tfSec>=(g_pmZ-g_pmA)*60*0.7 && g_pmH>g_pmL)
     { g_pmArm=true; g_pmNH=g_ssH; g_pmNL=g_ssL; }
   if(!g_pmArm || g_pmUsed || m<g_pmZ || m>=g_pmLast) return;
   int d=(b.c>g_pmH?1:(b.c<g_pmL?-1:0));
   if(d==0) return;
   g_pmUsed=true;                               // mỗi ngày một lần; phá trong lúc EA tắt thì coi như lỡ
   if(!g_live || (InpDirection==DIR_LONG && d<0) || (InpDirection==DIR_SHORT && d>0) || KnownToday(nyEnd)) return;
   double atr=DayATR();
   SSetup s;
   DaySetup(s,d,14,nyEnd);
   s.c1h=g_pmH; s.c1l=g_pmL;                    // vùng trước giờ mở cửa
   s.cisd=(d>0?g_pmH:g_pmL);
   s.swing=(d>0?g_pmL:g_pmH);                   // phía đối diện = SL
   s.c2h=atr;
   s.c2o=(d>0?g_pmNH:g_pmNL);                   // đỉnh/đáy cả đêm
   s.c2c=b.c; s.refClose=b.c;
   s.discount=(d>0?b.c>g_pmNH:b.c<g_pmNL);      // phá luôn đỉnh/đáy cả đêm
   s.htfName=(d>0?"đỉnh vùng":"đáy vùng");
   s.ctx=D1Tag(d);
   PlanLevels(s);
   string why="";
   if(atr<=0) why="chưa đủ 14 phiên để biết biên độ ngày";
   else if(InpPreMaxADR>0 && g_pmH-g_pmL>InpPreMaxADR*atr) why="vùng trước giờ mở cửa quá rộng";
   else if(NewsBlocked()) why="cú phá trúng lúc tin mạnh";
   DayDecide(s,why);
  }

//+------------------------------------------------------------------+
//| MÔ HÌNH GIỜ CHỐT TỶ GIÁ TOKYO (USDJPY, EURJPY, GBPJPY, khung M1) |
//|  Ngân hàng Nhật chốt tỷ giá trong ngày lúc 9:55. Các ngày chia    |
//|  hết cho 5 (gotobi) là hạn thanh toán, nhu cầu mua USD dồn vào    |
//|  trước giờ chốt và hết sau đó.                                    |
//+------------------------------------------------------------------+
int WeekDay(int y,int m,int d)
  {
   MqlDateTime x;
   TimeToStruct((datetime)0,x);
   x.year=y; x.mon=m; x.day=d; x.hour=0; x.min=0; x.sec=0;
   datetime t=StructToTime(x);
   TimeToStruct(t,x);
   return(x.day_of_week);
  }

int NthMonday(int y,int m,int n) { return(1+(8-WeekDay(y,m,1))%7+7*(n-1)); }

// Ngày lễ chính của Nhật, chưa tính nghỉ bù (luật 2007-2099)
bool JpFeast(int y,int m,int d)
  {
   if(m==1)  return(d==1 || d==NthMonday(y,1,2));
   if(m==2)  return(d==11 || (y>=2020 && d==23));
   if(m==3)  return(d==(int)MathFloor(20.8431+0.242194*(y-1980)-MathFloor((y-1980)/4.0)));       // xuân phân
   if(m==4)  return(d==29 || (y==2019 && d==30));
   if(m==5)  return(d==3 || d==4 || d==5 || (y==2019 && (d==1 || d==2)));
   if(m==7)  return(y==2020?(d==23 || d==24):(y==2021?(d==22 || d==23):d==NthMonday(y,7,3)));
   if(m==8)  return(y>=2016 && d==(y==2020?10:(y==2021?8:11)));
   if(m==9)  return(d==NthMonday(y,9,3) || d==(int)MathFloor(23.2488+0.242194*(y-1980)-MathFloor((y-1980)/4.0)));   // thu phân
   if(m==10) return((y==2019 && d==22) || (y!=2020 && y!=2021 && d==NthMonday(y,10,2)));
   if(m==11) return(d==3 || d==23);
   if(m==12) return(y<=2018 && d==23);
   return(false);
  }

// Ngân hàng Nhật nghỉ: cuối tuần, ngày lễ, nghỉ bù, 31/12 tới 3/1
bool JpClosed(long day)
  {
   MqlDateTime x;
   TimeToStruct((datetime)(day*86400),x);
   if(x.day_of_week==0 || x.day_of_week==6) return(true);
   if((x.mon==1 && x.day<=3) || (x.mon==12 && x.day==31)) return(true);
   if(JpFeast(x.year,x.mon,x.day)) return(true);
   // lễ rơi vào Chủ nhật thì nghỉ bù vào ngày thường kế tiếp
   MqlDateTime p;
   for(int k=1;k<=x.day_of_week;k++)
     {
      TimeToStruct((datetime)((day-k)*86400),p);
      if(!JpFeast(p.year,p.mon,p.day)) break;
      if(p.day_of_week==0) return(true);
     }
   // ngày kẹp giữa hai ngày lễ cũng được nghỉ
   MqlDateTime q;
   TimeToStruct((datetime)((day-1)*86400),p);
   TimeToStruct((datetime)((day+1)*86400),q);
   return(JpFeast(p.year,p.mon,p.day) && JpFeast(q.year,q.mon,q.day));
  }

// Hôm nay có phải ngày thanh toán không; trả về số ngày gốc (10, 15, ...), 0 = không phải
int FixDay(long day)
  {
   if(day==g_fxDay) return(g_fxNum);
   g_fxDay=day; g_fxNum=0;
   if(JpClosed(day)) return(0);
   string k[];
   int c=StringSplit(InpFixDays,',',k);
   // các ngày nghỉ ngay sau hôm nay được dồn về hôm nay
   for(long d=day;d<day+12;d++)
     {
      if(d>day && !JpClosed(d)) break;
      MqlDateTime x,y;
      TimeToStruct((datetime)(d*86400),x);
      TimeToStruct((datetime)((d+1)*86400),y);
      for(int i=0;i<c;i++)
        {
         int n=(int)StringToInteger(k[i]);
         if(x.day==n || (y.mon!=x.mon && n>x.day)) g_fxNum=n;       // tháng 2 không có ngày 30: lấy ngày cuối tháng
        }
     }
   return(g_fxNum);
  }

// Giờ phải đóng của lệnh mở lúc t0 (giờ Tokyo)
bool FixOver(int dir,datetime t0,datetime now)
  {
   long a=(long)ToJST(t0), b=(long)ToJST(now);
   return(b>=(a/86400)*86400+(dir>0?595:g_fxEnd)*60);
  }

bool FixKnown(datetime jst,int dir)
  {
   string pre=_Symbol+"-"+PairName()+"-"+TimeToString(jst,TIME_DATE);
   for(int i=g_nKnown-1;i>=0 && i>g_nKnown-50;i--)
      if(StringFind(g_known[i],pre)==0 && StringFind(g_known[i],dir>0?"-M":"-B",StringLen(pre))>0) return(true);
   return(false);
  }

void FixSignal(int d,datetime jst,int num)
  {
   if((InpDirection==DIR_LONG && d<0) || (InpDirection==DIR_SHORT && d>0) || FixKnown(jst,d)) return;
   double atr=DayATR();
   double bid=SymbolInfoDouble(_Symbol,SYMBOL_BID);
   SSetup s;
   DaySetup(s,d,15,ToNY(TimeCurrent()));
   s.id=_Symbol+"-"+PairName()+"-"+TimeToString(jst,TIME_DATE|TIME_MINUTES)+(d>0?"-M":"-B");     // mã theo ngày Tokyo
   StringReplace(s.id," ","_");
   s.score=num;                                 // ngày thanh toán gốc
   s.c1h=g_ssH; s.c1l=g_ssL;                    // đỉnh, đáy phiên tới lúc này
   s.c2h=atr; s.c2c=bid; s.refClose=bid; s.cisd=bid; s.swing=bid;
   s.ctx=D1Tag(d);
   s.htfName="giờ chốt Tokyo";
   PlanLevels(s);
   string why="";
   if(atr<=0)              { s.risk=0; why="chưa đủ 14 phiên để biết biên độ ngày"; }
   else if(NewsBlocked())  why="trúng lúc tin mạnh";
   DayDecide(s,why);
  }

void FixTick()
  {
   // tới giờ thì đóng, kể cả lệnh nhận lại sau khi khởi động
   for(int i=0;i<g_nSet;i++)
      if(g_set[i].state==ST_OPEN && FixOver(g_set[i].dir,g_set[i].tOpen,TimeCurrent()))
        { CloseAll(g_set[i].dir>0?"tới giờ chốt Tokyo":"hết giờ giữ"); ManageOpen(); break; }
   datetime jst=ToJST(TimeCurrent());
   long day=(long)jst/86400;
   int m=MinuteOfDay(jst);
   bool buy=(m<10 && g_fxBuy!=day && InpFixBuy && NameHas("USDJPY"));
   bool sell=(m>=595 && m<597 && g_fxSell!=day && InpFixSell);   // quá 2 phút sau giờ chốt thì lỡ, không đuổi
   if(!buy && !sell) return;
   int num=FixDay(day);
   if(num==0) { if(buy) g_fxBuy=day; else g_fxSell=day; return; }
   if(buy)
     {
      MqlDateTime x;
      TimeToStruct(jst,x);
      g_fxBuy=day;
      if(x.mon==12 && x.day==25) return;        // đêm Giáng sinh sàn đóng cửa sớm, không giữ lệnh qua
      FixSignal(1,jst,num);
      return;
     }
   if(CountOpen()>0) return;                    // lệnh mua chưa đóng xong: đợi tick sau
   g_fxSell=day;
   FixSignal(-1,jst,num);
  }

//+------------------------------------------------------------------+
//| CẤU TRÚC THỊ TRƯỜNG (BOS / CHoCH, quét swing, FVG)               |
//|  Swing: đỉnh/đáy cao/thấp hơn InpSmcSwing nến mỗi bên.            |
//|  Nến đóng qua swing gần nhất = phá cấu trúc: cùng chiều với lần   |
//|  phá trước là BOS, ngược chiều là CHoCH.                          |
//+------------------------------------------------------------------+
int ZMin(int k) { int t=(k==0?5:(k==1?15:60)); return(MathMax(t,g_tfSec/60)); }
int ZP(long j)  { return((int)(j%ZB)); }

void SmcReset()
  {
   for(int k=0;k<ZN;k++)
     {
      g_zt[k]=0; g_zHas[k]=false; g_zKey[k]=0; g_zkH[k]=0; g_zkL[k]=0; g_zkC[k]=0;
      g_zSH[k]=0; g_zSL[k]=0; g_zjH[k]=-1; g_zjL[k]=-1; g_zuH[k]=true; g_zuL[k]=true;
      g_zTr[k]=0; g_zBk[k]=-1000; g_zSwB[k]=-1000; g_zSwS[k]=-1000;
     }
   g_evBk=0; g_evSw=0; g_nPend=0;
   g_zsDay=0; g_zsN=0; g_zsH=0; g_zsL=0; g_pdH=0; g_pdL=0; g_zaH=0; g_zaL=0; g_zaN=0; g_zMid=0;
   for(int i=0;i<4;i++) g_smcUsed[i]=0;
  }

void PendDrop(int i)
  {
   for(int k=i;k<g_nPend-1;k++) g_pend[k]=g_pend[k+1];
   g_nPend--;
  }

void PendClear(int dir)
  {
   for(int i=g_nPend-1;i>=0;i--) if(g_pend[i].dir==dir) PendDrop(i);
  }

void PendAdd(int dir,double lv,double org,double brk,long bar)
  {
   ArrayResize(g_pend,g_nPend+1,32);
   g_pend[g_nPend].dir=dir; g_pend[g_nPend].lv=lv; g_pend[g_nPend].org=org; g_pend[g_nPend].brk=brk; g_pend[g_nPend].bar=bar;
   g_nPend++;
  }

// Nến đóng qua swing: tìm điểm gốc của nhịp phá và FVG gần giá nhất trong nhịp
void ZBreak(int k,int d,long j)
  {
   bool turn=(g_zTr[k]==-d);
   double lvl=(d>0?g_zSH[k]:g_zSL[k]);
   long a=(d>0?g_zjH[k]:g_zjL[k]);
   if(a<j-ZB+2) a=j-ZB+2;
   if(a<0) a=0;
   long g=a;
   for(long q=a;q<j;q++)
      if(d>0?g_zl[k][ZP(q)]<g_zl[k][ZP(g)]:g_zh[k][ZP(q)]>g_zh[k][ZP(g)]) g=q;
   double org=(d>0?g_zl[k][ZP(g)]:g_zh[k][ZP(g)]);
   g_zTr[k]=d; g_zBk[k]=j;
   if(d>0) g_zuH[k]=true; else g_zuL[k]=true;
   if(k==1) { g_evBk=d; g_evCh=turn; g_evOrg=org; g_evLv=lvl; }
   if(k!=0) return;
   PendClear(-d);                                // cấu trúc đổi chiều thì FVG phía kia hết giá trị
   if(!turn) return;                             // thiết lập 1 chỉ dùng CHoCH
   for(long q=j;q>=g+2;q--)
     {
      if(d>0?g_zl[k][ZP(q)]>g_zh[k][ZP(q-2)]:g_zh[k][ZP(q)]<g_zl[k][ZP(q-2)])
        { PendAdd(d,d>0?g_zl[k][ZP(q)]:g_zh[k][ZP(q)],org,lvl,j); break; }
     }
  }

void ZClose(int k)
  {
   if(!g_zHas[k]) return;
   g_zHas[k]=false;
   long j=g_zt[k];
   double h=g_zkH[k], l=g_zkL[k], c=g_zkC[k];
   g_zh[k][ZP(j)]=h; g_zl[k][ZP(j)]=l; g_zc[k][ZP(j)]=c;
   g_zt[k]++;
   if(k==0)
      for(int i=g_nPend-1;i>=0;i--)
         if(j-g_pend[i].bar>=96 || (g_pend[i].dir>0?l<g_pend[i].org:h>g_pend[i].org)) PendDrop(i);
   int w=InpSmcSwing;
   if(j<2*w+1) return;
   // quét swing rồi đóng lại phía cũ
   if(g_zjL[k]>=0 && !g_zuL[k] && l<g_zSL[k] && c>g_zSL[k]) { g_zSwB[k]=j; if(k==1) { g_evSw=1;  g_evExt=l; g_evSwL=g_zSL[k]; } }
   if(g_zjH[k]>=0 && !g_zuH[k] && h>g_zSH[k] && c<g_zSH[k]) { g_zSwS[k]=j; if(k==1) { g_evSw=-1; g_evExt=h; g_evSwL=g_zSH[k]; } }
   // phá cấu trúc
   if(!g_zuH[k] && c>g_zSH[k])      ZBreak(k,1,j);
   else if(!g_zuL[k] && c<g_zSL[k]) ZBreak(k,-1,j);
   // swing mới được xác nhận
   long p=j-w;
   bool ph=true, pl=true;
   for(long q=p-w;q<=p+w;q++)
     {
      if(q==p) continue;
      double qh=g_zh[k][ZP(q)], ql=g_zl[k][ZP(q)];
      if(qh>g_zh[k][ZP(p)] || (q<p && qh==g_zh[k][ZP(p)])) ph=false;
      if(ql<g_zl[k][ZP(p)] || (q<p && ql==g_zl[k][ZP(p)])) pl=false;
     }
   if(ph) { g_zSH[k]=g_zh[k][ZP(p)]; g_zjH[k]=p; g_zuH[k]=false; }
   if(pl) { g_zSL[k]=g_zl[k][ZP(p)]; g_zjL[k]=p; g_zuL[k]=false; }
  }

// Đỉnh, đáy ngày trước nhìn từ phiên day
bool PrevDay(long day,double &hi,double &lo)
  {
   if(day!=g_zsDay && (long)g_zsN*g_tfSec>=18000) { hi=g_zsH; lo=g_zsL; }
   else { hi=g_pdH; lo=g_pdL; }
   return(hi>0 && lo>0);
  }

// Chạy cho mọi mô hình vì nhãn SMC / ICT cần trạng thái này
void SmcFeed(SBar &b,datetime nyEnd)
  {
   g_evBk=0; g_evSw=0;
   // FVG đã bị chạm trong nến này; lúc chạy trực tiếp thì đã xử lý theo từng tick
   if(g_pair==PAIR_SMC)
      for(int i=0;i<g_nPend;i++)
        {
         if(g_pend[i].dir>0?b.l>g_pend[i].lv:b.h<g_pend[i].lv) continue;
         SPend x=g_pend[i];
         PendDrop(i); i--;
         if(!g_live) SmcTry(1,x.dir,x.org,true,x.lv,x.brk,b.ny,b.o,false);
        }
   long dk=DayKey(b.ny);
   int r=Rel(MinuteOfDay(b.ny));
   if(dk!=g_zsDay)
     {
      if((long)g_zsN*g_tfSec>=18000) { g_pdH=g_zsH; g_pdL=g_zsL; }       // phiên lễ dưới 5 giờ thì bỏ
      g_zsDay=dk; g_zsN=0; g_zsH=b.h; g_zsL=b.l;
      g_zaN=0; g_zaH=0; g_zaL=0; g_zMid=0;
     }
   g_zsN++;
   g_zsH=MathMax(g_zsH,b.h); g_zsL=MathMin(g_zsL,b.l);
   if(r>=g_asA && r<g_asZ)
     {
      if(g_zaN==0) { g_zaH=b.h; g_zaL=b.l; }
      g_zaH=MathMax(g_zaH,b.h); g_zaL=MathMin(g_zaL,b.l);
      g_zaN++;
     }
   if(g_zMid<=0 && r>=360) g_zMid=b.o;
   long ke=DayKey(nyEnd);
   int  re=Rel(MinuteOfDay(nyEnd));
   for(int k=0;k<ZN;k++)
     {
      int m=ZMin(k);
      long key=dk*2000+r/m;
      if(g_zHas[k] && g_zKey[k]!=key) ZClose(k);
      if(!g_zHas[k]) { g_zHas[k]=true; g_zKey[k]=key; g_zkH[k]=b.h; g_zkL[k]=b.l; }
      g_zkH[k]=MathMax(g_zkH[k],b.h); g_zkL[k]=MathMin(g_zkL[k],b.l); g_zkC[k]=b.c;
      if(ke*2000+re/m!=key) ZClose(k);
     }
  }

string ZWord(int k) { return(g_zTr[k]>0?"tang":(g_zTr[k]<0?"giam":"chua ro")); }

//+------------------------------------------------------------------+
//| NHÃN SMC / ICT                                                    |
//|  Lệnh do luật SMC sinh ra (3 thiết lập SMC) mang nhãn SMC; do luật|
//|  ICT sinh ra (ICT 10h, C2/C3, CRT+ABS) mang nhãn ICT. Các mô hình |
//|  còn lại không thuộc trường phái nào: bên nào đủ nhiều điều kiện  |
//|  hơn thì mang nhãn bên đó, bằng nhau thì ICT vì chúng dựa vào giờ.|
//+------------------------------------------------------------------+
string SmcItem(int i)
  {
   if(i==0) return("cấu trúc M15 cùng chiều");
   if(i==1) return("cấu trúc H1 cùng chiều");
   if(i==2) return("có BOS/CHoCH M15 cùng chiều trong 2 giờ qua");
   if(i==3) return("có quét swing M15 trong 2 giờ qua");
   return("giá ở nửa có lợi của nhịp swing M15 (nửa dưới khi mua, nửa trên khi bán)");
  }
string IctItem(int i)
  {
   if(i==0) return("trong killzone");
   if(i==1) return("đúng phía giá mở cửa nửa đêm");
   if(i==2) return("phiên này đã quét đỉnh/đáy vùng Á hoặc ngày trước ở phía ngược");
   if(i==3) return("bias D1 cùng chiều");
   return("có FVG M15 cùng chiều trong 1 giờ qua");
  }

bool IctKillzone(datetime ny)
  {
   int m=MinuteOfDay(ny);
   return(m>=1200 || (m>=120 && m<300) || (m>=420 && m<660) || (m>=810 && m<960));
  }

void LeanCalc(SSetup &s)
  {
   if(s.lean!=0) return;
   int d=s.dir;
   double p=(s.entry>0?s.entry:SymbolInfoDouble(_Symbol,SYMBOL_BID));
   datetime ny=ToNY(TimeCurrent());
   int a=0,b=0;
   long j=g_zt[1];
   if(g_zTr[1]==d) a|=1;
   if(g_zTr[2]==d) a|=2;
   if(g_zTr[1]==d && j-g_zBk[1]<=8) a|=4;
   if(j-(d>0?g_zSwB[1]:g_zSwS[1])<=8) a|=8;
   if(g_zSH[1]>g_zSL[1] && g_zSL[1]>0 && d*(p-(g_zSH[1]+g_zSL[1])/2.0)<0) a|=16;
   if(IctKillzone(ny)) b|=1;
   if(DayKey(ny)==g_zsDay && g_zMid>0 && d*(p-g_zMid)<0) b|=2;
   if(DayKey(ny)==g_zsDay && ((g_pdH>0 && (d>0?g_zsL<g_pdL:g_zsH>g_pdH)) || (g_zaN>0 && Rel(MinuteOfDay(ny))>=g_asZ && (d>0?g_zsL<g_zaL:g_zsH>g_zaH)))) b|=4;
   if(s.bias==d) b|=8;
   for(int i=1;i<=4 && j-i-2>=0;i++)
      if(d>0?g_zl[1][ZP(j-i)]>g_zh[1][ZP(j-i-2)]:g_zh[1][ZP(j-i)]<g_zl[1][ZP(j-i-2)]) { b|=16; break; }
   s.smc=a; s.ict=b;
   if(s.type>=16)                    s.lean=1;
   else if(s.type<=10 || s.type==13) s.lean=2;
   else                              s.lean=(Bits(a)>Bits(b)?1:2);
  }

string TextLean(SSetup &s)
  {
   string y="",z="";
   for(int i=0;i<5;i++)
     {
      if(((s.smc>>i)&1)==1) y+=(y==""?"":"; ")+SmcItem(i);
      if(((s.ict>>i)&1)==1) z+=(z==""?"":"; ")+IctItem(i);
     }
   string t="NHÃN: "+LeanName(s.lean);
   if(s.type>=16)                    t+=" (tín hiệu sinh ra từ luật SMC).";
   else if(s.type<=10 || s.type==13) t+=" (tín hiệu sinh ra từ luật ICT).";
   else                              t+=" (mô hình này không thuộc riêng trường phái nào, nhãn theo bên đủ nhiều điều kiện hơn).";
   t+=" SMC "+IntegerToString(Bits(s.smc))+"/5"+(y==""?"":": "+y)+". ICT "+IntegerToString(Bits(s.ict))+"/5"+(z==""?"":": "+z)+".\r\n";
   return(t);
  }

//+------------------------------------------------------------------+
//| MÔ HÌNH SMC (XAUUSD, NAS100, US500; EURUSD chỉ chạy ảo)          |
//+------------------------------------------------------------------+
string SmcName(int set) { return(set==1?"SMC1 QUETNGAY":(set==2?"SMC2 PHACAUTRUC":"SMC3 QUETSWING")); }

bool SmcInputs()
  {
   string w[4];
   string q[];
   string z=InpSmcSetups;
   w[1]=InpSmcTime1; w[2]=InpSmcTime2; w[3]=InpSmcTime3;
   StringToUpper(z);
   if(z=="AUTO" || z=="") z=(NameHas("XAU,GOLD")?"23":(IsUSIndex()?"1":"123"));
   g_smcOn[0]=false;
   int on=0;
   for(int i=1;i<=3;i++)
     {
      g_smcOn[i]=(StringFind(z,IntegerToString(i))>=0);
      if(g_smcOn[i]) on++;
      if(StringSplit(w[i],'-',q)!=2 || ParseHM(q[0])<0 || ParseHM(q[1])<0 || Rel(ParseHM(q[1]))<=Rel(ParseHM(q[0])))
        { Print("InpSmcTime",IntegerToString(i)," sai dinh dang, vi du 06:00-11:00"); return(false); }
      g_smcA[i]=Rel(ParseHM(q[0])); g_smcZ[i]=Rel(ParseHM(q[1]));
     }
   if(on==0) { Print("InpSmcSetups phai co 1, 2 hoac 3"); return(false); }
   if(InpSmcSwing<2 || InpSmcSwing>10 || InpSmcMinSL<0 || InpSmcBE_R<0) { Print("InpSmcSwing phai tu 2 toi 10; InpSmcMinSL, InpSmcBE_R phai >= 0"); return(false); }
   Print("SMC: thiet lap dang bat ",z);
   return(true);
  }

// Nhật ký đã có tín hiệu của thiết lập này trong phiên đó chưa (mã phân tích có giờ New York)
bool SmcKnown(int set,long day)
  {
   string pre=_Symbol+"-SMC"+IntegerToString(set)+"-";
   for(int i=g_nKnown-1;i>=0 && i>g_nKnown-60;i--)
     {
      if(StringFind(g_known[i],pre)!=0) continue;
      string t=StringSubstr(g_known[i],StringLen(pre),16);
      StringReplace(t,"_"," ");
      if(DayKey(StringToTime(t))==day) return(true);
     }
   return(false);
  }

// Đủ điều kiện thì vào; mỗi phiên mỗi thiết lập một lần. live = false: tín hiệu xảy ra lúc EA chưa chạy, coi như lỡ
void SmcTry(int set,int d,double org,bool turn,double lvl,double brk,datetime ny,double px,bool live)
  {
   long day=DayKey(ny);
   int r=Rel(MinuteOfDay(ny));
   if(!g_smcOn[set] || g_smcUsed[set]==day || r<g_smcA[set] || r>=g_smcZ[set]) return;
   double atr=DayATR();
   double hi=0,lo=0;
   if(atr<=0 || !PrevDay(day,hi,lo)) return;
   double en=px;
   if(set==1)
     {
      en=(d>0?MathMin(lvl,px):MathMax(lvl,px));
      if(d>0?en>=lo:en<=hi) return;               // phải còn ở ngoài đỉnh/đáy ngày trước
     }
   if(set==3 && (d>0?px<=hi:px>=lo)) return;       // phải đang đi tiếp ngoài đỉnh/đáy ngày trước
   if(set==2)
     {
      if(day!=g_zsDay || r<g_asZ || g_zaN*g_tfSec<(g_asZ-g_asA)*60*0.7) return;
      bool up=(g_zsH>g_zaH), dn=(g_zsL<g_zaL);
      if(d>0?(!up || dn):(!dn || up)) return;      // từ 18:00 chỉ một phía của vùng Á bị vượt, và cùng chiều lệnh
     }
   if(d*(en-org)<InpSmcMinSL*atr) return;
   g_smcUsed[set]=day;
   if(!live || (InpDirection==DIR_LONG && d<0) || (InpDirection==DIR_SHORT && d>0) || SmcKnown(set,day)) return;
   SSetup s;
   DaySetup(s,d,15+set,ny);
   s.id=_Symbol+"-SMC"+IntegerToString(set)+"-"+TimeToString(ny,TIME_DATE|TIME_MINUTES)+(d>0?"-M":"-B");
   StringReplace(s.id," ","_");
   s.c1h=(set==2?g_zaH:hi); s.c1l=(set==2?g_zaL:lo);
   s.c2h=atr; s.c2o=brk; s.c2c=px; s.refClose=px;
   s.cisd=lvl; s.swing=org;
   s.cisdInC2=turn;
   s.discount=(g_zTr[2]==d);
   s.fvg=(set==1);
   s.htfName=(set==2?"vùng Á":"ngày trước");
   s.ctx=D1Tag(d);
   PlanLevels(s);
   string why="";
   if(InpTestedOnly && !InpSmcUS500Sell && d<0 && IsUSIndex() && !IsNas()) why="bán US500 chưa có lợi thế khi đo, chỉ theo dõi ảo";
   else if(NewsBlocked()) why="trúng lúc tin mạnh";
   DayDecide(s,why);
  }

// Thiết lập 1: giá chạm FVG, bắt theo từng tick
void SmcTick()
  {
   if(g_nPend==0) return;
   double bid=SymbolInfoDouble(_Symbol,SYMBOL_BID);
   for(int i=0;i<g_nPend;i++)
     {
      if(g_pend[i].dir>0?bid>g_pend[i].lv:bid<g_pend[i].lv) continue;
      SPend x=g_pend[i];
      PendDrop(i); i--;
      SmcTry(1,x.dir,x.org,true,x.lv,x.brk,ToNY(TimeCurrent()),bid,true);
     }
  }

// Thiết lập 2 và 3: xét ngay khi nến M15 đóng
void SmcSignal(datetime ny)
  {
   if(g_evBk==0 && g_evSw==0) return;
   double px=(g_live?SymbolInfoDouble(_Symbol,SYMBOL_BID):g_bars[g_nBars-1].c);
   if(g_evSw!=0) SmcTry(3,g_evSw,g_evExt,false,g_evSwL,g_evSwL,ny,px,g_live);
   if(g_evBk!=0) SmcTry(2,g_evBk,g_evOrg,g_evCh,g_evLv,g_evLv,ny,px,g_live);
  }

string ExitName()
  {
   if(InpExit==EXIT_LIQ_HOLD)   return("dat roi de yen, TP o vung thanh khoan");
   if(InpExit==EXIT_LIQ_MANAGE) return("TP o vung thanh khoan, co doi SL");
   return("TP theo phuong phap, co doi SL");
  }

string TextStop(int type)
  {
   if(InpExit==EXIT_LIQ_HOLD) return(" ĐẶT RỒI ĐỂ YÊN: không dời SL, không dời TP, không thoát sớm.");
   if(type>=16) return(InpSmcBE_R>0?" Khi lãi "+DoubleToString(InpSmcBE_R,1)+"R, dời SL về entry.":"");
   if(type==12 && InpNoiseTrail>0) return(" Khi lãi "+DoubleToString(InpNoiseTrail,1)+"R, SL về entry rồi chạy theo sau giá "+DoubleToString(InpNoiseTrail,1)+"R.");
   if(type==14) return(InpPreBE_R>0?" Khi lãi "+DoubleToString(InpPreBE_R,1)+"R, dời SL về entry.":"");
   if(InpBE_R>0) return(" Khi lãi "+DoubleToString(InpBE_R,1)+"R, dời SL về entry.");
   return("");
  }

string TextDay(SSetup &s,string decision,int n,int w,double avg,string last)
  {
   string t="";
   t+="==================================================================\r\n";
   t+="PHÂN TÍCH "+s.id+"\r\n";
   t+="Giờ server "+TStr(TimeCurrent())+" | New York "+TStr(ToNY(TimeCurrent()))+" | mô hình "+(s.type==11?"phá vùng Á":(s.type==12?"vùng nhiễu":(s.type==14?"phá vùng trước giờ mở cửa":(s.type==15?"giờ chốt Tokyo":(s.type>=16?"SMC thiết lập "+IntegerToString(s.type-15):"CRT + ABS")))))+"\r\n";
   if(s.type==11)
     {
      double wd=s.c1h-s.c1l;
      t+="1. VÙNG Á ("+InpAsiaRange+" NY): đỉnh "+P(s.c1h)+", đáy "+P(s.c1l)+", rộng "+P(wd)+(s.c2h>0?" = "+DoubleToString(100.0*wd/s.c2h,0)+"% biên độ ngày trung bình":"")+".\r\n";
      t+="2. CÚ PHÁ: giá "+(s.dir>0?"vượt đỉnh ":"thủng đáy ")+P(s.cisd)+" lúc "+TStr(s.nyCreated)+" (NY), phiên "+s.session+". Đây là lần phá đầu tiên trong phiên.\r\n";
      t+="3. LẬP LUẬN: đi theo chiều phá, không đoán đảo chiều. Số liệu 2010-2026: thắng dưới một nửa số lần, nhưng lần thắng lớn hơn lần thua.\r\n";
     }
   else if(s.type==14)
     {
      double wd=s.c1h-s.c1l;
      t+="1. VÙNG TRƯỚC GIỜ MỞ CỬA ("+InpPreRange+" NY): đỉnh "+P(s.c1h)+", đáy "+P(s.c1l)+", rộng "+P(wd)+(s.c2h>0?" = "+DoubleToString(100.0*wd/s.c2h,0)+"% biên độ ngày trung bình":"")+".\r\n";
      t+="2. CÚ PHÁ: nến M1 đóng "+P(s.c2c)+(s.dir>0?", trên đỉnh ":", dưới đáy ")+P(s.cisd)+" lúc "+TStr(s.nyCreated)+" (NY). "+(s.dir>0?"Đỉnh":"Đáy")+" cả đêm "+P(s.c2o)+(s.discount?" cũng đã bị phá":" chưa bị phá")+".\r\n";
      t+="3. LẬP LUẬN: tiền vào lúc 9:30 đẩy giá rời vùng tích lũy và NAS100 thường đi tiếp theo chiều đó. Đo 2010-2026: thắng khoảng 4 trên 10 lần, lần thắng lớn hơn lần thua. Vùng rộng trên "+DoubleToString(100.0*InpPreMaxADR,0)+"% biên độ ngày thì bỏ vì nhóm đó lỗ.\r\n";
     }
   else if(s.type==15)
     {
      t+="1. LỊCH: giờ Tokyo "+TStr(ToJST(TimeCurrent()))+", ngày thanh toán "+IntegerToString(s.score)+" của các công ty Nhật"+". Ngân hàng chốt tỷ giá lúc 9:55.\r\n";
      t+="2. GIÁ: "+P(s.c2c)+"; phiên này có đỉnh "+P(s.c1h)+", đáy "+P(s.c1l)+"; biên độ ngày trung bình "+P(s.c2h)+".\r\n";
      t+=(s.dir>0?"3. LẬP LUẬN: nhu cầu mua USD để trả tiền hàng dồn vào trước 9:55 nên USDJPY thường lên từ đêm trước. Đo 2007-2026: thắng khoảng 54%, ngày thường không có hiện tượng này.\r\n"
                 :"3. LẬP LUẬN: nhu cầu mua USD hết sau giờ chốt nên giá thường lùi lại trong buổi sáng Tokyo. Đo 2007-2026: thắng khoảng một nửa nhưng lần thắng lớn hơn lần thua; ngày thường không có hiện tượng này.\r\n");
     }
   else if(s.type==16)
     {
      t+="1. THANH KHOẢN: giá đã lấy "+(s.dir>0?"đáy":"đỉnh")+" ngày trước "+P(s.dir>0?s.c1l:s.c1h)+" và vẫn ở "+(s.dir>0?"dưới":"trên")+" mức đó.\r\n";
      t+="2. CẤU TRÚC M5: đảo chiều (CHoCH), nến M5 đóng "+(s.dir>0?"trên đỉnh":"dưới đáy")+" swing "+P(s.c2o)+"; "+(s.dir>0?"đáy":"đỉnh")+" của nhịp là "+P(s.swing)+".\r\n";
      t+="3. LẬP LUẬN: các lệnh dừng ngoài "+(s.dir>0?"đáy":"đỉnh")+" ngày trước đã khớp, cấu trúc nhỏ đổi chiều, giá hồi về FVG M5 "+P(s.cisd)+" thì vào. Đo 2010-2026: thắng khoảng 1 trên 4 lần, lần thắng rất dài.\r\n";
     }
   else if(s.type==17)
     {
      t+="1. BỐI CẢNH: từ 18:00 New York giá đã vượt "+(s.dir>0?"đỉnh":"đáy")+" vùng Á "+P(s.dir>0?s.c1h:s.c1l)+", phía còn lại "+P(s.dir>0?s.c1l:s.c1h)+" chưa bị chạm tới.\r\n";
      t+="2. CẤU TRÚC M15: "+(s.cisdInC2?"đảo chiều (CHoCH)":"tiếp diễn (BOS)")+", nến M15 đóng "+(s.dir>0?"trên đỉnh":"dưới đáy")+" swing "+P(s.cisd)+"; "+(s.dir>0?"đáy":"đỉnh")+" của nhịp là "+P(s.swing)+".\r\n";
      t+="3. LẬP LUẬN: đi theo phía thanh khoản mà phiên này đang nhắm tới. Đo 2006-2026 trên vàng: thắng khoảng 1 trên 3 lần, lần thắng dài hơn lần thua. Cùng nguồn lợi thế với mô hình phá vùng Á.\r\n";
     }
   else if(s.type==18)
     {
      t+="1. XU HƯỚNG NGÀY: giá đang "+(s.dir>0?"trên đỉnh":"dưới đáy")+" ngày trước "+P(s.dir>0?s.c1h:s.c1l)+".\r\n";
      t+="2. QUÉT THANH KHOẢN M15: nến M15 quét "+(s.dir>0?"đáy":"đỉnh")+" swing "+P(s.cisd)+" tới "+P(s.swing)+" rồi đóng lại "+(s.dir>0?"trên":"dưới")+" mức đó.\r\n";
      t+="3. LẬP LUẬN: cú quét lấy lệnh dừng của người vào sớm rồi giá đi tiếp theo chiều của ngày. Đo 2006-2026 trên vàng: thắng khoảng 1 trên 3 lần; số lệnh còn ít.\r\n";
     }
   else if(s.type==13)
     {
      t+="1. CRT H1: nến 1 có đỉnh "+P(s.c1h)+", đáy "+P(s.c1l)+". Nến 2 "+(s.dir>0?"quét xuống "+P(s.c2l):"quét lên "+P(s.c2h))+" rồi đóng lại trong vùng tại "+P(s.c2c)+". Cú quét lấy luôn "+s.htfName+" "+P(s.cisd)+".\r\n";
      t+="2. ABS: nến M15 tạo điểm quét có khối lượng "+DoubleToString(s.c2o,1)+" lần trung bình 20 nến nhưng đóng ở nửa ngược lại, tức lực "+(s.dir>0?"bán":"mua")+" bị hấp thụ.\r\n";
      t+="3. LẬP LUẬN: thanh khoản ngoài "+s.htfName+" đã bị lấy mà giá không đi tiếp. Không ngược nến D1 gần nhất. Mô hình này chưa đủ bằng chứng nên mặc định chỉ chạy ảo.\r\n";
     }
   else
     {
      t+="1. VÙNG NHIỄU lúc "+TStr(s.nyCreated)+" (NY): biên trên "+P(s.c1h)+", biên dưới "+P(s.c1l)+". Mở cửa 9:30 tại "+P(s.c2o)+(s.leg0>0?", đóng cửa phiên trước "+P(s.leg0):"")+".\r\n";
      t+="2. TÍN HIỆU: nến đóng "+P(s.c2c)+", ngoài "+s.htfName+" và "+(s.dir>0?"trên":"dưới")+" giá trung bình trong ngày "+P(s.c2l)+".\r\n";
      t+="3. LẬP LUẬN: giá đi xa hơn mức dao động thường gặp ở giờ này trong 14 phiên qua nên khả năng là ngày có xu hướng."+
         (s.leg0>0?" Khoảng trống mở cửa "+(s.c2o>=s.leg0?"+":"")+P(s.c2o-s.leg0)+(s.discount?", cùng chiều lệnh.":", ngược chiều lệnh: nhóm này gần 0 hoặc âm khi đo 2010-2026."):"")+"\r\n";
     }
   t+="4. BIAS D1 (chỉ tham khảo, không dùng để lọc): "+BiasName(s.bias)+", "+s.biasRule+".\r\n";
   t+="5. "+CrtText(s.dir)+(s.type==11 && NameHas("XAU,GOLD")?". Vàng chỉ bị lọc khi cú phá ngược nến D1 đã đóng phá vùng":"")+".\r\n";
   t+="6. KẾ HOẠCH: "+DirName(s.dir)+" "+P(s.entry)+" | SL "+P(s.sl)+" | TP "+TextTP(s)+(s.lot>0?" | lot "+LotStr(s.lot):"")+". Đóng muộn nhất "+(s.type==15?(s.dir>0?"9:55":InpFixEnd)+" giờ Tokyo":InpDayExit+" New York")+(s.type==12 && InpExit!=EXIT_LIQ_HOLD?", hoặc sớm hơn nếu giá quay lại trong vùng ở mốc 30 phút":"")+"."+TextStop(s.type)+"\r\n";
   if(InpExit!=EXIT_METHOD) t+="   THANH KHOẢN PHÍA TRƯỚC: "+(s.liqMap==""?"không còn đỉnh/đáy nào chưa bị quét":s.liqMap)+".\r\n";
   if(n>0)
      t+="7. NHỚ LẠI: "+IntegerToString(n)+" lần phân tích giống ("+Signature(s)+"), thắng "+DoubleToString(100.0*w/n,0)+"%, trung bình "+DoubleToString(avg,2)+"R. Gần nhất: "+last+".\r\n";
   else
      t+="7. NHỚ LẠI: chưa có lần nào giống ("+Signature(s)+").\r\n";
   t+=TextKelly();
   t+="8. SAI KHI: giá "+(s.dir>0?"xuống ":"lên ")+P(s.sl)+(s.type==11 || (s.type==14 && InpPreSL<=0)?" (phía đối diện của vùng)":(s.type==14?" ("+DoubleToString(100.0*InpPreSL,0)+"% biên độ ngày trung bình)":(s.type==13?" (điểm quét xa nhất)":(s.type==15?" ("+DoubleToString(100.0*(s.dir>0?InpFixBuySL:InpFixSellSL),0)+"% biên độ ngày trung bình)":(s.type==18?" (điểm quét xa nhất)":(s.type>=16?" ("+(s.dir>0?"đáy":"đỉnh")+" của nhịp phá)":""))))))+".\r\n";
   t+=TextLean(s);
   t+="QUYẾT ĐỊNH: "+decision+"\r\n";
   return(t);
  }

//+------------------------------------------------------------------+
//| VĂN BẢN PHÂN TÍCH                                                 |
//+------------------------------------------------------------------+
string TextAnalysis(SSetup &s,string decision)
  {
   int n,w;
   double avg;
   string last;
   MemStats(Signature(s),n,w,avg,last);
   if(s.type==10) return(TextIct(s,decision,n,w,avg,last));
   if(s.type>10)  return(TextDay(s,decision,n,w,avg,last));
   string sg=(s.dir>0?"đáy":"đỉnh");
   string t="";
   t+="==================================================================\r\n";
   t+="PHÂN TÍCH "+s.id+"\r\n";
   t+="Giờ server "+TStr(TimeCurrent())+" | New York "+TStr(ToNY(TimeCurrent()))+" | phiên "+s.session+"\r\n";
   t+="1. BIAS: "+BiasName(s.bias)+". Lý do: "+s.biasRule+".\r\n";
   t+="2. CẤU TRÚC ("+PairName()+"): nến 1 có đỉnh "+P(s.c1h)+", đáy "+P(s.c1l)+". Nến 2 mở "+P(s.c2o)+", đỉnh "+P(s.c2h)+", đáy "+P(s.c2l)+", đóng "+P(s.c2c)+".\r\n";
   if(s.type==2)
      t+="   Nến 2 quét "+sg+" nến 1 rồi đóng cửa trở lại vào trong -> mẫu C2 "+DirName(s.dir)+", kỳ vọng nến 3 mở rộng.\r\n";
   else
      t+="   Nến 2 đóng ngoài biên nến 1, nến 3 đóng mạnh ngược lại -> mẫu C3 "+DirName(s.dir)+", kỳ vọng nến 4 tiếp diễn.\r\n";
   t+="3. THANH KHOẢN LỚN BỊ QUÉT: "+s.htfName+".\r\n";
   t+="4. CISD: mức "+P(s.cisd)+", xác nhận lúc "+TStr(s.nyCisd)+" (NY), "+(s.cisdInC2?(s.type==2?"ngay trong nến 2":"trước khi nến 3 đóng"):(s.type==2?"sau khi nến 2 đóng":"sau khi nến 3 đóng"))+". FVG đi kèm: "+(s.fvg?"có":"không")+".\r\n";
   t+="5. VỊ TRÍ GIÁ: "+(s.discount?"thuận lợi (mua ở discount / bán ở premium)":"không thuận lợi (đã qua 50% biên độ)")+".\r\n";
   t+="6. ĐIỂM HỢP LƯU: "+IntegerToString(s.score)+"/100.\r\n";
   t+="7. KẾ HOẠCH: "+DirName(s.dir)+" "+P(s.entry)+" | SL "+P(s.sl)+" | TP "+TextTP(s);
   t+=(s.lot>0?" | lot "+LotStr(s.lot):"")+".\r\n";
   if(n>0)
      t+="8. NHỚ LẠI: "+IntegerToString(n)+" lần phân tích giống ("+Signature(s)+"), thắng "+DoubleToString(100.0*w/n,0)+"%, trung bình "+DoubleToString(avg,2)+"R. Gần nhất: "+last+".\r\n";
   else
      t+="8. NHỚ LẠI: chưa có lần nào giống ("+Signature(s)+").\r\n";
   t+="9. SAI KHI: giá "+(s.dir>0?"thủng ":"vượt ")+P(s.swing)+" ("+sg+" nến 2).\r\n";
   t+=TextLean(s);
   t+="QUYẾT ĐỊNH: "+decision+"\r\n";
   return(t);
  }

string TextIct(SSetup &s,string decision,int n,int w,double avg,string last)
  {
   string sg=(s.dir>0?"đáy":"đỉnh");
   double eq=(s.c1h+s.c1l)/2.0;
   string t="";
   t+="==================================================================\r\n";
   t+="PHÂN TÍCH "+s.id+"\r\n";
   t+="Giờ server "+TStr(TimeCurrent())+" | New York "+TStr(ToNY(TimeCurrent()))+" | mô hình ICT 10h\r\n";
   t+="1. THANH KHOẢN: giá đã quét "+s.htfName+". Phiên trước có đỉnh "+P(s.c1h)+", đáy "+P(s.c1l)+". Điểm quét xa nhất "+P(s.swing)+" lúc "+TStr(s.nySwing)+" (NY).\r\n";
   t+="2. PHÁ CẤU TRÚC (M3): giá "+(s.dir>0?"vượt đỉnh nhỏ ":"thủng đáy nhỏ ")+P(s.cisd)+", xác nhận ở nến "+TStr(s.nyCisd)+" (NY).\r\n";
   t+="3. FVG: vùng "+P(MathMin(s.c2l,s.c2h))+" - "+P(MathMax(s.c2l,s.c2h))+" để lại trong nhịp phá.\r\n";
   t+="4. VỊ TRÍ GIÁ: mở cửa nửa đêm "+P(s.c2o)+", giữa biên độ ngày trước "+P(eq)+". "+DirName(s.dir)+" tại "+P(s.entry)+" là "
      +((s.dir>0?s.entry<s.c2o:s.entry>s.c2o)?"đúng":"sai")+" phía với giá nửa đêm và "
      +((s.dir>0?s.entry<eq:s.entry>eq)?"đúng":"sai")+" phía với giữa biên độ.\r\n";
   t+="5. BIAS D1 (chỉ tham khảo, không dùng để lọc): "+BiasName(s.bias)+", "+s.biasRule+".\r\n";
   t+="6. ĐIỂM ĐIỀU KIỆN: "+IntegerToString(s.score)+"/100. "+CrtText(s.dir)+" (chỉ ghi để đối chiếu).\r\n";
   t+="7. KẾ HOẠCH: "+DirName(s.dir)+" "+P(s.entry)+" | SL "+P(s.sl)+" | TP "+TextTP(s);
   t+=(s.lot>0?" | lot "+LotStr(s.lot):"")+". Đóng muộn nhất "+InpDayExit+" New York."+TextStop(10)+"\r\n";
   if(InpExit!=EXIT_METHOD) t+="   THANH KHOẢN PHÍA TRƯỚC: "+(s.liqMap==""?"không còn đỉnh/đáy nào chưa bị quét":s.liqMap)+".\r\n";
   if(n>0)
      t+="8. NHỚ LẠI: "+IntegerToString(n)+" lần phân tích giống ("+Signature(s)+"), thắng "+DoubleToString(100.0*w/n,0)+"%, trung bình "+DoubleToString(avg,2)+"R. Gần nhất: "+last+".\r\n";
   else
      t+="8. NHỚ LẠI: chưa có lần nào giống ("+Signature(s)+").\r\n";
   t+=TextKelly();
   t+="9. SAI KHI: giá "+(s.dir>0?"thủng ":"vượt ")+P(s.swing)+" ("+sg+" vừa quét).\r\n";
   t+=TextLean(s);
   t+="QUYẾT ĐỊNH: "+decision+"\r\n";
   return(t);
  }

string TextReview(SSetup &s,bool real,double R,double exitPrice,string how,double mfe,double mae)
  {
   string t="";
   t+="------------------------------------------------------------------\r\n";
   t+="KIỂM TRA LẠI "+s.id+" ["+LeanName(s.lean)+"]"+(real?" [LỆNH THẬT]":" [LỆNH ẢO - đã bỏ qua vì "+s.reason+"]")+"\r\n";
   t+="Kết quả: "+(R>0.05?"THẮNG ":(R<-0.05?"THUA ":"HÒA "))+DoubleToString(R,2)+"R, thoát tại "+P(exitPrice)+" ("+how+") lúc "+TStr(TimeCurrent())+" giờ server.\r\n";
   if(s.c3Known && s.refClose>0)
     {
      bool ok=(s.dir>0?s.c3c>s.refClose:s.c3c<s.refClose);
      t+=(s.type>=10?"Dự đoán nến H1 kế tiếp đi ":"Dự đoán nến kế tiếp mở rộng ")+(s.dir>0?"lên":"xuống")+": "+(ok?"ĐÚNG":"SAI")+" (đóng "+P(s.c3c)+" so với "+P(s.refClose)+").\r\n";
     }
   else t+="Dự đoán nến kế tiếp: lệnh kết thúc trước khi nến đóng.\r\n";
   t+="Bias lúc vào: "+BiasName(s.bias)+(s.bias==s.dir?" (thuận)":(s.bias==0?" (trung tính)":" (ngược)"))+". Bias hiện tại: "+BiasName(g_biasNow)+".\r\n";
   t+="Đi xa nhất có lợi "+DoubleToString(mfe,2)+"R, bất lợi "+DoubleToString(mae,2)+"R.\r\n";
   string note="";
   if(R<=-0.5)
     {
      if(mfe>=1.0)      note="đã có lúc lãi từ 1R rồi quay đầu trước khi SL được dời -> bình thường, dời sớm hơn làm giảm lãi khi đo 2010-2026";
      else if(mfe<0.3 && s.type==11) note="phá giả: giá quay lại vùng gần như ngay -> so độ rộng vùng và giờ phá với các lần trước trong bộ nhớ";
      else if(mfe<0.3 && s.type==12) note="ra khỏi vùng nhiễu nhưng không đi tiếp -> so giờ vào và khoảng trống mở cửa với các lần trước trong bộ nhớ";
      else if(mfe<0.3 && s.type==14) note="phá giả ngay sau giờ mở cửa -> so độ rộng vùng và việc phá đỉnh/đáy cả đêm với các lần trước trong bộ nhớ";
      else if(mfe<0.3 && s.type==15) note="dòng tiền thanh toán không đẩy giá như mọi khi -> so ngày trong tháng và tin Nhật hôm đó với các lần trước trong bộ nhớ";
      else if(mfe<0.3 && s.type==16) note="lấy thanh khoản ngày trước nhưng không đảo chiều -> CHoCH M5 chỉ là nhịp hồi, so cấu trúc H1 với các lần trước trong bộ nhớ";
      else if(mfe<0.3 && s.type==17) note="phá cấu trúc M15 rồi quay lại ngay -> so BOS/CHoCH và cấu trúc H1 với các lần trước trong bộ nhớ";
      else if(mfe<0.3 && s.type==18) note="cú quét swing kéo dài thành đảo chiều -> so giờ vào và cấu trúc H1 với các lần trước trong bộ nhớ";
      else if(mfe<0.3 && s.type==13) note="cú quét không quay đầu: hấp thụ không giữ được giá -> so khối lượng và phiên với các lần trước trong bộ nhớ";
      else if(mfe<0.3)  note="sai gần như ngay lập tức -> cú quét không phải swing thật, xem lại bias và mức thanh khoản";
      else              note="đi đúng hướng một đoạn nhưng không đủ lực -> xem lại vị trí giá và mức cản phía trước";
      if(s.bias!=s.dir && s.type<10) note+="; lệnh không thuận bias";
      if(!s.htfLevel && s.type<10)   note+="; nến 2 không quét mức thanh khoản lớn nào";
     }
   else if(R>0.05)
     {
      if(how=="TP")     note="giá tới đúng mốc TP"+(s.tpName!=""?" ("+s.tpName+")":"")+(mae<=-0.8?", nhưng trước đó đã suýt chạm SL":"");
      else if(mae<=-0.8) note="thắng nhưng đã suýt chạm SL -> đừng coi là mẫu đẹp";
      else              note="mô hình chạy đúng kịch bản";
     }
   else if(StringFind(how,"SL")==0) note="SL đã dời về entry nên lệnh không lỗ; giá đi có lợi "+DoubleToString(mfe,1)+"R rồi quay lại";
   else note="thoát sớm, chưa kết luận được";
   if(!real)
      note+=(R>0.05?"; bộ lọc đã bỏ lỡ lệnh thắng":(R<-0.05?"; bộ lọc đã tránh được lệnh thua":""));
   t+="Nhận xét: "+note+".\r\n";
   int n,w;
   double avg;
   string last;
   MemStats(Signature(s),n,w,avg,last);
   if(n>0)
      t+="Bộ nhớ sau cập nhật ("+Signature(s)+"): "+IntegerToString(n)+" lần, thắng "+DoubleToString(100.0*w/n,0)+"%, trung bình "+DoubleToString(avg,2)+"R.\r\n";
   return(t);
  }

void CsvAnalysis(SSetup &s,string decision)
  {
   string r="PHANTICH;"+s.id+";"+Signature(s)+";"+TStr(TimeCurrent())+";"+TStr(ToNY(TimeCurrent()))+";"+decision+";"+s.reason+";"+
            IntegerToString(s.bias)+";"+IntegerToString(s.score)+";"+(s.htfLevel?"1":"0")+";"+(s.cisdInC2?"1":"0")+";"+(s.fvg?"1":"0")+";"+(s.discount?"1":"0")+";"+
            P(s.c1h)+";"+P(s.c1l)+";"+P(s.c2o)+";"+P(s.c2h)+";"+P(s.c2l)+";"+P(s.c2c)+";"+P(s.cisd)+";"+
            P(s.entry)+";"+P(s.sl)+";"+P(s.tp)+";"+LotStr(s.lot)+";"+IntegerToString((long)s.ticket)+";"+IntegerToString(s.type)+";"+(s.type>=10?CrtCsv():"-")+";"+DoubleToString(s.riskMoney,2)+";"+LeanName(s.lean)+";"+IntegerToString(s.smc)+";"+IntegerToString(s.ict)+";"+s.tpName+"\r\n";
   AppendFile(g_fileCsv,r);
  }

void CsvResult(SSetup &s,bool real,double R,double entry,double exitPrice,datetime tIn,string how,double mfe,double mae)
  {
   string r="KETQUA;"+s.id+";"+Signature(s)+";"+DoubleToString(R,3)+";"+(real?"THAT":"AO")+";"+TStr(tIn)+";"+TStr(TimeCurrent())+";"+
            P(entry)+";"+P(exitPrice)+";"+how+";"+DoubleToString(mfe,2)+";"+DoubleToString(mae,2)+";"+IntegerToString(s.score)+";"+s.reason+";"+LeanName(s.lean)+"\r\n";
   AppendFile(g_fileCsv,r);
  }

void Finish(int i,bool real,double R,double entry,double exitPrice,datetime tIn,string how,double mfe,double mae)
  {
   MemAdd(Signature(g_set[i]),R,real,g_set[i].id,real || StringFind(g_set[i].reason,"Kelly")==0,g_set[i].lean);
   string t=TextReview(g_set[i],real,R,exitPrice,how,mfe,mae);
   AppendFile(g_fileTxt,t);
   CsvResult(g_set[i],real,R,entry,exitPrice,tIn,how,mfe,mae);
   if(real) { g_lastText=t; Print("Ket qua ",g_set[i].id,": ",DoubleToString(R,2),"R (",how,")"); }
  }

//+------------------------------------------------------------------+
//| BỘ LỌC VÀ QUẢN LÝ RỦI RO                                          |
//+------------------------------------------------------------------+
double SpreadNow() { return(SymbolInfoDouble(_Symbol,SYMBOL_ASK)-SymbolInfoDouble(_Symbol,SYMBOL_BID)); }

// SL mới tính theo R so với entry; -1 = giữ SL gốc. best = mức lãi xa nhất đã đạt
double StopR(int type,double best)
  {
   if(InpExit==EXIT_LIQ_HOLD) return(-1.0);                       // đặt rồi để yên: không bao giờ dời SL
   if(type>=16) return(InpSmcBE_R>0 && best>=InpSmcBE_R?MathMin(InpBE_Off,InpSmcBE_R-0.1):-1.0);
   if(type==12 && InpNoiseTrail>0) return(best>=InpNoiseTrail?MathMax(best-InpNoiseTrail,InpBE_Off):-1.0);
   if(type==14) return(InpPreBE_R>0 && best>=InpPreBE_R?MathMin(InpBE_Off,InpPreBE_R-0.1):-1.0);
   if(InpBE_R>0 && best>=InpBE_R) return(MathMin(InpBE_Off,InpBE_R-0.1));
   return(-1.0);
  }

// Số giây còn lại của phiên giao dịch theo lịch của sàn; -1 = đang ngoài phiên, -2 = sàn không cho biết lịch
int SessionLeft()
  {
   MqlDateTime d;
   TimeToStruct(TimeCurrent(),d);
   long now=d.hour*3600+d.min*60+d.sec;
   datetime a,b;
   bool any=false;
   for(int k=0;k<10;k++)
     {
      if(!SymbolInfoSessionTrade(_Symbol,(ENUM_DAY_OF_WEEK)d.day_of_week,k,a,b)) break;
      any=true;
      long f=(long)a,t=(long)b;
      if(t<=f) t=86400;
      if(now<f || now>=t) continue;
      // phiên chạy qua nửa đêm: nối với phiên bắt đầu 00:00 hôm sau
      if(t>=86400-60 && SymbolInfoSessionTrade(_Symbol,(ENUM_DAY_OF_WEEK)((d.day_of_week+1)%7),0,a,b) && (long)a<=60) t=86400+((long)b<=(long)a?86400:(long)b);
      return((int)(t-now));
     }
   if(any) return(-1);
   for(int w=0;w<7;w++) if(SymbolInfoSessionTrade(_Symbol,(ENUM_DAY_OF_WEEK)w,0,a,b)) return(-1);
   return(-2);
  }

// Lịch tuần của sàn đang bị rút ngắn (nghỉ lễ)? Strategy Tester áp lịch hiện tại cho cả giai đoạn
string ShortDays()
  {
   string nm[5]={"T2","T3","T4","T5","T6"};
   string r="";
   for(int w=1;w<=5;w++)
     {
      long sum=0;
      datetime a,b;
      for(int k=0;k<10;k++)
        {
         if(!SymbolInfoSessionTrade(_Symbol,(ENUM_DAY_OF_WEEK)w,k,a,b)) break;
         sum+=((long)b<=(long)a?86400:(long)b)-(long)a;
        }
      if(sum<20*3600) r+=(r==""?"":", ")+nm[w-1]+" "+DoubleToString(sum/3600.0,1)+"h";
     }
   return(r);
  }

int CountOpen()
  {
   int n=0;
   for(int i=PositionsTotal()-1;i>=0;i--)
     {
      ulong tk=PositionGetTicket(i);
      if(tk==0) continue;
      if(PositionGetString(POSITION_SYMBOL)==_Symbol && PositionGetInteger(POSITION_MAGIC)==g_magic) n++;
     }
   for(int i=OrdersTotal()-1;i>=0;i--)
     {
      ulong tk=OrderGetTicket(i);
      if(tk==0) continue;
      if(OrderGetString(ORDER_SYMBOL)==_Symbol && OrderGetInteger(ORDER_MAGIC)==g_magic) n++;
     }
   return(n);
  }

// Lịch kinh tế của MT5 chỉ có khi chạy thật; trong Strategy Tester bộ lọc tự tắt
bool NewsBlocked()
  {
   if(!InpUseNews) return(false);
   if((bool)MQLInfoInteger(MQL_TESTER))
     {
      if(!g_newsWarned) { Print("Strategy Tester khong co lich kinh te: bo loc tin tam tat"); g_newsWarned=true; }
      return(false);
     }
   datetime now=TimeTradeServer();
   if((long)now-(long)g_newsCheck<20) return(g_newsBlock);
   g_newsCheck=now;
   g_newsBlock=false;
   MqlCalendarValue v[];
   datetime a=(datetime)((long)now-InpNewsAfter*60);
   datetime b=(datetime)((long)now+InpNewsBefore*60);
   string cur[2]={"USD","JPY"};
   for(int c=0;c<(NameHas("JPY")?2:1) && !g_newsBlock;c++)
     {
      if(!CalendarValueHistory(v,a,b,NULL,cur[c])) continue;
      for(int i=0;i<ArraySize(v);i++)
        {
         MqlCalendarEvent e;
         if(!CalendarEventById(v[i].event_id,e)) continue;
         if(e.importance==CALENDAR_IMPORTANCE_HIGH) { g_newsBlock=true; break; }
        }
     }
   return(g_newsBlock);
  }

//+------------------------------------------------------------------+
//| VỐN MỖI LỆNH THEO KELLY / THORP                                   |
//|  Lợi thế ban đầu = số đo 2010-2026 chia đôi (kết quả thật thường  |
//|  kém số đo). Mỗi kết quả trong nhật ký kéo ước lượng về thực tế.  |
//|  f = lợi thế / E[R^2]. Cược = InpKellyFrac x f x phần được lỗ.    |
//+------------------------------------------------------------------+
// mu = R trung bình (đã chia đôi), m2 = E[R^2], co = hệ số giảm vì tương quan với các mô hình khác
// Số đo gốc riêng cho từng cách thoát lệnh: 0 = theo phương pháp, 1 = đặt rồi để yên, 2 = thanh khoản có dời SL
void PriorBy(double &mu,double &m2,double u0,double v0,double u1,double v1,double u2,double v2)
  {
   if(InpExit==EXIT_LIQ_HOLD)        { mu=u1; m2=v1; }
   else if(InpExit==EXIT_LIQ_MANAGE) { mu=u2; m2=v2; }
   else                              { mu=u0; m2=v0; }
  }

bool EdgePrior(double &mu,double &m2,double &co)
  {
   mu=0; m2=2.0; co=1.0;
   if(g_pair==PAIR_ASIA)
     {
      if(NameHas("XAU,GOLD")) { PriorBy(mu,m2, 0.078,2.70, 0.073,2.78, 0.075,2.52); co=1.0; return(true); }
      if(NameHas("USDJPY"))   { PriorBy(mu,m2, 0.040,1.85, 0.038,1.85, 0.036,1.75); co=0.8; return(true); }
     }
   if(g_pair==PAIR_NOISE && IsNas())   { PriorBy(mu,m2, 0.066,0.83, 0.061,1.55, 0.066,0.89); co=0.9; return(true); }
   if(g_pair==PAIR_PREOPEN && IsNas()) { PriorBy(mu,m2, 0.052,1.72, 0.047,1.94, 0.052,1.76); co=0.7; return(true); }
   if(g_pair==PAIR_SMC)
     {
      if(NameHas("XAU,GOLD")) { PriorBy(mu,m2, 0.080,6.20, 0.071,5.30, 0.068,4.90); co=0.5; return(true); }
      if(IsNas())             { PriorBy(mu,m2, 0.140,14.80, 0.140,17.10, 0.138,15.30); co=0.8; return(true); }
      if(IsUSIndex())         { PriorBy(mu,m2, 0.120,16.00, 0.120,16.00, 0.107,16.00); co=0.6; return(true); }
     }
   if(g_pair==PAIR_FIX)
     {
      if(NameHas("USDJPY")) { PriorBy(mu,m2, 0.058,1.06, 0.057,1.09, 0.057,1.06); co=0.9; return(true); }
      if(NameHas("EURJPY")) { PriorBy(mu,m2, 0.059,1.21, 0.059,1.56, 0.059,1.54); co=0.6; return(true); }
      if(NameHas("GBPJPY")) { PriorBy(mu,m2, 0.050,1.13, 0.050,1.31, 0.050,1.29); co=0.5; return(true); }
     }
   if(g_pair==PAIR_ICT_10H && IsNas()) { PriorBy(mu,m2, 0.070,1.66, 0.039,1.95, 0.047,1.83); co=0.8; return(true); }
   if(g_pair==PAIR_ICT_10H && IsUSIndex()) { PriorBy(mu,m2, 0.105,1.81, 0.100,2.57, 0.105,2.46); co=0.9; return(true); }
   if(g_pair==PAIR_CRT_ABS && IsNas()) { mu=0.050; m2=5.50; co=0.7; return(true); }
   return(false);                                // chưa đo được lợi thế: không có gì để tính Kelly
  }

void KellyNow(SKelly &k)
  {
   double mu0,m20,co;
   k.ok=EdgePrior(mu0,m20,co);
   k.mu=mu0; k.m2=m20; k.f=0; k.n=0; k.avg=0; k.z=0; k.bank=0; k.pct=0; k.full=0;
   double bal=AccountInfoDouble(ACCOUNT_BALANCE);
   if(!k.ok || bal<=0) return;
   double sr=0,sq=0;
   for(int i=0;i<g_nMem;i++)
      if(g_mem[i].use) { sr+=g_mem[i].r; sq+=g_mem[i].r*g_mem[i].r; k.n++; }
   // số lệnh cần có để nhật ký nặng ngang số đo gốc: phương sai chia bình phương lợi thế
   double n0=(InpKellyN0>0?InpKellyN0:m20/(mu0*mu0));
   k.mu=(n0*mu0+sr)/(n0+k.n);
   k.m2=(n0*m20+sq)/(n0+k.n);
   if(k.n>0)
     {
      k.avg=sr/k.n;
      double va=k.m2-k.mu*k.mu;
      if(va>0) k.z=(k.avg-2.0*mu0)/MathSqrt(va/k.n);
     }
   if(k.mu>0 && k.m2>0) k.f=k.mu/k.m2;
   // vốn cược là phần còn được phép lỗ, vì chạm sàn là hết cuộc chơi; đang lãi thì không tăng quá mức ban đầu
   double L=(InpTotalDDPct>0?InpTotalDDPct:10.0)/100.0;
   k.bank=L*bal;
   if(InpTotalDDPct>0 && g_baseBal>0)
      k.bank=MathMax(0.0,MathMin(k.bank,MathMin(bal,AccountInfoDouble(ACCOUNT_EQUITY))-g_baseBal*(1.0-L)));
   k.pct=MathMin(InpKellyFrac*100.0*k.f*co*k.bank/bal,InpKellyMaxPct);
   k.full=InpKellyMaxPct*k.bank/(L*bal);         // trần cho lot tối thiểu, co lại theo phần còn được lỗ
  }

// Rủi ro mỗi lệnh lúc này (% balance); lim = mức tối đa được chấp nhận khi phải dùng lot tối thiểu
double RiskNow(double &lim)
  {
   lim=InpMaxRiskMinLot;
   if(InpSizing!=SIZE_KELLY) return(InpRiskPct);
   SKelly k;
   KellyNow(k);
   if(!k.ok) return(InpRiskPct);
   lim=MathMin(lim,k.full);
   return(k.pct);
  }

string TextKelly()
  {
   if(InpSizing!=SIZE_KELLY) return("");
   SKelly k;
   KellyNow(k);
   if(!k.ok) return("   VỐN: mô hình này chưa có số đo lợi thế nên dùng mức cố định "+DoubleToString(InpRiskPct,2)+"%.\r\n");
   string t="   VỐN (Kelly/Thorp): lợi thế ước tính "+DoubleToString(k.mu,3)+"R mỗi lệnh, E[R^2] "+DoubleToString(k.m2,2)+", Kelly đầy đủ "+DoubleToString(100.0*k.f,1)+"% của phần được lỗ. ";
   t+="Phần được lỗ còn "+DoubleToString(k.bank,0)+" "+AccountInfoString(ACCOUNT_CURRENCY)+(InpTotalDDPct>0?" (sàn "+DoubleToString(g_baseBal*(1.0-InpTotalDDPct/100.0),0)+")":"")+". Cược "+DoubleToString(k.pct,2)+"% vốn.";
   if(k.n>0) t+=" Đã học "+IntegerToString(k.n)+" kết quả, trung bình "+DoubleToString(k.avg,3)+"R, lệch "+DoubleToString(k.z,1)+" độ lệch chuẩn so với số đo gốc"+(k.n>=30 && k.z<-2.0?" -> CẢNH BÁO: kém hơn hẳn số đo":"")+".";
   return(t+"\r\n");
  }

// Tổng rủi ro tới SL của mọi vị thế do bot này mở trên các biểu đồ (% balance)
double OpenRiskPct()
  {
   double sum=0;
   double bal=AccountInfoDouble(ACCOUNT_BALANCE);
   if(bal<=0) return(0);
   for(int i=PositionsTotal()-1;i>=0;i--)
     {
      ulong tk=PositionGetTicket(i);
      if(tk==0) continue;
      long mg=PositionGetInteger(POSITION_MAGIC);
      if(mg<InpMagic || mg>=InpMagic+700) continue;
      double sl=PositionGetDouble(POSITION_SL);
      if(sl<=0) continue;
      double pl=0;
      if(!OrderCalcProfit(PositionGetInteger(POSITION_TYPE)==POSITION_TYPE_BUY?ORDER_TYPE_BUY:ORDER_TYPE_SELL,PositionGetString(POSITION_SYMBOL),
                          PositionGetDouble(POSITION_VOLUME),PositionGetDouble(POSITION_PRICE_OPEN),sl,pl)) continue;
      if(pl<0) sum-=pl;                          // SL đã về entry thì không còn rủi ro
     }
   for(int i=OrdersTotal()-1;i>=0;i--)           // lệnh chờ có thể khớp cùng lúc, tính như đang mở
     {
      ulong tk=OrderGetTicket(i);
      if(tk==0) continue;
      long mg=OrderGetInteger(ORDER_MAGIC);
      if(mg<InpMagic || mg>=InpMagic+700) continue;
      double sl=OrderGetDouble(ORDER_SL);
      if(sl<=0) continue;
      long ty=OrderGetInteger(ORDER_TYPE);
      bool buy=(ty==ORDER_TYPE_BUY || ty==ORDER_TYPE_BUY_LIMIT || ty==ORDER_TYPE_BUY_STOP);
      double pl=0;
      if(!OrderCalcProfit(buy?ORDER_TYPE_BUY:ORDER_TYPE_SELL,OrderGetString(ORDER_SYMBOL),
                          OrderGetDouble(ORDER_VOLUME_CURRENT),OrderGetDouble(ORDER_PRICE_OPEN),sl,pl)) continue;
      if(pl<0) sum-=pl;
     }
   return(100.0*sum/bal);
  }

// Số chữ số lẻ theo bước lot của sàn (0.01 -> 2, 0.001 -> 3)
int LotDigits()
  {
   double st=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_STEP);
   for(int d=0;d<8;d++) if(MathAbs(NormalizeDouble(st,d)-st)<1e-9) return(d);
   return(8);
  }

string LotStr(double lot) { return(DoubleToString(lot,MathMax(2,LotDigits()))); }

double CalcLot(double dist,double mul,double &money,double &riskPct)
  {
   money=0; riskPct=0;
   double tv=SymbolInfoDouble(_Symbol,SYMBOL_TRADE_TICK_VALUE_LOSS);
   if(tv<=0) tv=SymbolInfoDouble(_Symbol,SYMBOL_TRADE_TICK_VALUE);
   double ts=SymbolInfoDouble(_Symbol,SYMBOL_TRADE_TICK_SIZE);
   double st=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_STEP);
   double mn=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MIN);
   double mx=MathMin(InpMaxLot,SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MAX));
   double bal=AccountInfoDouble(ACCOUNT_BALANCE);
   if(tv<=0 || ts<=0 || st<=0 || dist<=0 || bal<=0) return(0);
   double perLot=dist/ts*tv;
   double lim=0;
   double want=RiskNow(lim);
   double lot=MathFloor(bal*want*mul/100.0/perLot/st+1e-9)*st;
   if(lot<mn)
     {
      if(mn*perLot<=bal*lim/100.0) lot=mn;
      else return(0);
     }
   lot=MathMin(lot,mx);
   lot=NormalizeDouble(lot,LotDigits());
   money=lot*perLot;
   riskPct=100.0*money/bal;
   return(lot);
  }

void DailyReset()
  {
   long dk=(long)TimeCurrent()/86400;
   if(dk==g_dayKey) return;
   g_dayKey=dk;
   g_dayStart=MathMax(AccountInfoDouble(ACCOUNT_BALANCE),AccountInfoDouble(ACCOUNT_EQUITY));
   g_dayTrades=0;
  }

// Khởi động lại giữa ngày: tính lại vốn đầu ngày và số lệnh đã vào từ lịch sử
void RestoreDay()
  {
   datetime a=(datetime)(((long)TimeCurrent()/86400)*86400);
   if(!HistorySelect(a,(datetime)((long)TimeCurrent()+60))) return;
   double sum=0;
   int n=0;
   for(int i=0;i<HistoryDealsTotal();i++)
     {
      ulong dl=HistoryDealGetTicket(i);
      if(dl==0) continue;
      long ty=HistoryDealGetInteger(dl,DEAL_TYPE);
      if(ty!=DEAL_TYPE_BUY && ty!=DEAL_TYPE_SELL) continue;
      sum+=HistoryDealGetDouble(dl,DEAL_PROFIT)+HistoryDealGetDouble(dl,DEAL_SWAP)+HistoryDealGetDouble(dl,DEAL_COMMISSION);
      if(HistoryDealGetInteger(dl,DEAL_ENTRY)==DEAL_ENTRY_IN && HistoryDealGetInteger(dl,DEAL_MAGIC)==g_magic
         && HistoryDealGetString(dl,DEAL_SYMBOL)==_Symbol) n++;
     }
   g_dayStart=MathMax(g_dayStart,AccountInfoDouble(ACCOUNT_BALANCE)-sum);
   g_dayTrades=n;
  }

bool DailyLimitHit()
  {
   if(InpDailyLossPct<=0 || g_dayStart<=0) return(false);
   return(AccountInfoDouble(ACCOUNT_EQUITY)<=g_dayStart*(1.0-InpDailyLossPct/100.0));
  }

void CheckTotalDD()
  {
   if(g_locked && CountOpen()>0) { CloseAll("khóa DD"); return; }     // lần đóng đầu tiên thất bại thì thử lại
   if(g_locked || InpTotalDDPct<=0 || g_baseBal<=0) return;
   if(AccountInfoDouble(ACCOUNT_EQUITY)<=g_baseBal*(1.0-InpTotalDDPct/100.0))
     {
      g_locked=true;
      g_lockReason="sụt "+DoubleToString(InpTotalDDPct,1)+"% từ vốn gốc";
      CloseAll("khóa DD");
      AppendFile(g_fileTxt,"\r\n*** KHÓA BOT "+TStr(TimeCurrent())+": "+g_lockReason+". Muốn chạy tiếp, đặt InpStartBalance bằng vốn mới rồi gắn lại EA. ***\r\n");
      Print("KHOA BOT: ",g_lockReason);
     }
  }

// Sàn đóng cửa thì đợi 1 phút; lỗi khác (đổi giá, tắt Algo Trading, quá nhiều yêu cầu...) đợi 3 giây
void CloseWait()
  {
   int w=(g_trade.ResultRetcode()==TRADE_RETCODE_MARKET_CLOSED?60:3);
   g_closeRetry=(datetime)MathMax((long)g_closeRetry,(long)TimeCurrent()+w);
  }

void CloseAll(string why)
  {
   if(TimeCurrent()<g_closeRetry) return;
   g_closeWhy=why;
   for(int i=OrdersTotal()-1;i>=0;i--)
     {
      ulong tk=OrderGetTicket(i);
      if(tk==0) continue;
      if(OrderGetString(ORDER_SYMBOL)==_Symbol && OrderGetInteger(ORDER_MAGIC)==g_magic && !g_trade.OrderDelete(tk)) CloseWait();
     }
   for(int i=PositionsTotal()-1;i>=0;i--)
     {
      ulong tk=PositionGetTicket(i);
      if(tk==0) continue;
      if(PositionGetString(POSITION_SYMBOL)!=_Symbol || PositionGetInteger(POSITION_MAGIC)!=g_magic) continue;
      if(!g_trade.PositionClose(tk)) CloseWait();
     }
  }

bool IsFridayStop(datetime ny)
  {
   if(!InpCloseFriday) return(false);
   MqlDateTime d;
   TimeToStruct(ny,d);
   return(d.day_of_week==5 && d.hour*60+d.min>=g_friMin && d.hour<18);
  }

//+------------------------------------------------------------------+
//| VÀO LỆNH                                                          |
//+------------------------------------------------------------------+
// Hệ số mốc TP của mô hình; 0 = tắt TP
double TPInput(SSetup &s)
  {
   if(s.type==10) return(InpTPIct);
   if(s.type==11 || s.type==17) return(InpTPAsia);
   if(s.type==12) return(InpTPNoise);
   if(s.type==13) return(InpTPCrt);
   if(s.type==14) return(InpTPPre);
   if(s.type==15) return(s.dir>0?InpTPFixBuy:InpTPFixSell);
   if(s.type==16) return(InpTPSmc1);
   if(s.type==18) return(InpTPSmc3);
   return(0);
  }

// Mốc giá của phương pháp. Trả về 0 nếu thiếu dữ liệu
double TPLevel(SSetup &s,double k,string &name)
  {
   double atr=DayATR();
   double w=s.c1h-s.c1l;
   string kx=DoubleToString(k,1);
   StringReplace(kx,".",",");
   if(s.type==11 || s.type==17 || s.type==14)                 // chiếu độ rộng vùng ra ngoài biên bị phá
     {
      if(w<=0) return(0);
      name=kx+" lần độ rộng "+(s.type==14?"vùng trước giờ mở cửa":"vùng Á")+" tính từ "+(s.dir>0?"đỉnh":"đáy")+" vùng";
      return(s.dir>0?s.c1h+k*w:s.c1l-k*w);
     }
   if(s.type==10 || s.type==16 || s.type==13)                 // đi về phía đối diện của biên độ vừa bị quét
     {
      if(w<=0) return(0);
      string sc=(s.type==13?"nến 1":"ngày trước");
      name=(MathAbs(k-1.0)<0.005?(s.dir>0?"đỉnh ":"đáy ")+sc:(MathAbs(k-0.5)<0.005?"giữa biên độ "+sc:DoubleToString(100.0*k,0)+"% biên độ "+sc));
      return(s.dir>0?s.c1l+k*w:s.c1h-k*w);
     }
   if(atr<=0) return(0);
   kx=DoubleToString(k,2);
   StringReplace(kx,".",",");
   if(s.type==12)
     {
      name=kx+" biên độ ngày tính từ entry";
      return(s.entry+s.dir*k*atr);
     }
   double lo=(s.type==15?s.c1l:g_ssL), hi=(s.type==15?s.c1h:g_ssH);
   if(hi<=0 || lo<=0) return(0);
   name=kx+" biên độ ngày tính từ "+(s.dir>0?"đáy":"đỉnh")+" của phiên";
   return(s.dir>0?lo+k*atr:hi-k*atr);
  }

string TextTP(SSetup &s)
  {
   if(s.tp<=0) return("không đặt");
   return(P(s.tp)+(s.tpName!=""?" ("+s.tpName+")":"")+", RR "+DoubleToString(s.risk>0?MathAbs(s.tp-s.entry)/s.risk:0,1));
  }

void PlanLevels(SSetup &s)
  {
   double sp=SpreadNow();
   double buf=(s.type>=10?0:InpSLBufferATR*g_atr);
   double bid=SymbolInfoDouble(_Symbol,SYMBOL_BID);
   double ask=SymbolInfoDouble(_Symbol,SYMBOL_ASK);
   if(MarketEntry(s)) s.entry=(s.dir>0?ask:bid);
   else                       s.entry=(s.dir>0?s.cisd+sp:s.cisd);
   // giá đã ở dưới mức limit thì vào theo giá hiện tại
   if(!MarketEntry(s))
     {
      if(s.dir>0 && ask<s.entry) s.entry=ask;
      if(s.dir<0 && bid>s.entry) s.entry=bid;
     }
   s.sl=(s.dir>0?s.swing-buf:s.swing+buf+sp);
   if(s.type==12) s.sl=s.entry-s.dir*InpNoiseSL*DayATR();
   if(s.type==14 && InpPreSL>0) s.sl=s.entry-s.dir*InpPreSL*DayATR();
   if(s.type==15) s.sl=s.entry-s.dir*(s.dir>0?InpFixBuySL:InpFixSellSL)*DayATR();
   s.entry=NormalizeDouble(s.entry,_Digits);
   s.sl=NormalizeDouble(s.sl,_Digits);
   s.risk=(s.dir>0?s.entry-s.sl:s.sl-s.entry);
   if(s.risk<=0) { s.tp=0; return; }
   s.tpName="";
   if(s.type<10 && InpTPMode==TP_PROJECTION)
     {
      s.tp=s.leg0+s.dir*InpProjection*MathAbs(s.leg0-s.swing);
      s.tpName="projection "+DoubleToString(InpProjection,1)+" của nhịp quét";
     }
   else if(s.type<10) { s.tp=s.entry+s.dir*InpTP_R*s.risk; s.tpName=DoubleToString(InpTP_R,1)+"R"; }
   else
     {
      double k=TPInput(s);
      string nm="", map="";
      double lq=(InpExit==EXIT_METHOD?0:LiqTarget(s,nm,map));
      s.liqMap=map;
      if(lq<=0 && k<=0) { s.tp=0; s.tpName=""; return; }     // tắt TP: chỉ để so sánh khi backtest
      s.tp=(lq>0?lq:TPLevel(s,k,nm));
      s.tpName=nm;
      if(lq<=0 && InpExit!=EXIT_METHOD) s.tpName+=", vì phía trước không còn vùng thanh khoản nào cách từ "+DoubleToString(InpLiqMinR,1)+"R";
      if(s.tp<=0) { s.tp=s.entry+s.dir*InpTP_R*s.risk; s.tpName=DoubleToString(InpTP_R,1)+"R (không tính được mốc)"; }
      double nearest=s.entry+s.dir*InpTPMinR*s.risk;
      if(s.dir*(s.tp-nearest)<0) { s.tp=nearest; s.tpName+=", quá gần nên đẩy ra "+DoubleToString(InpTPMinR,1)+"R"; }
     }
   s.tp=NormalizeDouble(s.tp,_Digits);
  }

// Trả về chuỗi rỗng nếu được phép vào lệnh, ngược lại là lý do bỏ qua
string CheckFilters(SSetup &s)
  {
   if(s.risk<=0) return("SL không hợp lệ");
   if(s.type==2 && !InpUseC2) return("mẫu C2 đang tắt");
   if(s.type==3 && !InpUseC3) return("mẫu C3 đang tắt");
   if(InpUseBias && s.type<10 && s.bias!=s.dir) return(s.bias==0?"không có bias":"ngược bias");
   if(InpNeedFVG && s.type<=10 && !s.fvg) return("không có FVG");
   if(InpNeedLevel && s.type<=10 && !s.htfLevel) return("không quét mức thanh khoản lớn");
   if(s.type<=10 && s.score<InpMinScore) return("điểm hợp lưu thấp");
   if(InpTPMode==TP_PROJECTION && s.type<10 && s.dir*(s.tp-s.entry)<InpMinRR*s.risk) return("RR dưới mức tối thiểu");
   if(InpMemMode==MEM_FILTER)
     {
      int n,w;
      double avg;
      string last;
      MemStats(Signature(s),n,w,avg,last);
      if(n>=InpMemMinN && avg<=InpMemMinAvgR) return("bộ nhớ: mẫu này đang lỗ");
     }
   if(g_locked) return("bot đang khóa");
   if(DailyLimitHit()) return("đã chạm giới hạn lỗ ngày");
   if(g_dayTrades>=InpMaxTradesDay) return("đủ số lệnh trong ngày");
   if(CountOpen()>0) return("đang có lệnh khác");
   if(InpMaxSpread>0 && SpreadNow()>InpMaxSpread) return("spread cao");
   double lim=0;
   double want=RiskNow(lim);
   if(InpMaxOpenRisk>0 && OpenRiskPct()+want>InpMaxOpenRisk) return("tổng rủi ro đang mở trên các biểu đồ vượt mức");
   if(InpSizing==SIZE_KELLY && s.type>=10 && want<=0) return("Kelly = 0: lợi thế ước tính không còn dương, chỉ theo dõi ảo");
   return("");
  }

void StartShadow(SSetup &s)
  {
   if(!InpLogShadow) { s.shState=SH_DONE; return; }
   s.shEntry=s.entry; s.shSL=s.sl; s.shTP=s.tp;
   s.shOpen=(datetime)((long)TimeCurrent()/g_tfSec*g_tfSec);   // lệnh vào ngay đầu nến nên tính cả nến này
   s.shMfe=0; s.shMae=0;
   s.shState=(MarketEntry(s)?SH_OPEN:SH_WAITFILL);
  }

void Skip(int i,string why)
  {
   LeanCalc(g_set[i]);
   g_set[i].reason=why;
   g_set[i].decided=true;
   g_set[i].state=ST_DONE;
   string t=TextAnalysis(g_set[i],"BỎ QUA - "+why+".");
   AppendFile(g_fileTxt,t);
   CsvAnalysis(g_set[i],"BOQUA");
   AddKnown(g_set[i].id);
   if(g_set[i].risk>0) StartShadow(g_set[i]);
   g_lastText=t;
  }

// Khóa chung giữa các biểu đồ trong cùng một MT5, giữ trong lúc gửi lệnh. Quá 10 giây coi như bị bỏ quên
string LockName() { return("TTFM_KHOA_"+IntegerToString(AccountInfoInteger(ACCOUNT_LOGIN))); }

bool TradeLock()
  {
   if((bool)MQLInfoInteger(MQL_TESTER)) return(true);
   string n=LockName();
   for(int k=0;k<150;k++)
     {
      if(!GlobalVariableCheck(n)) GlobalVariableTemp(n);
      double now=(double)(long)TimeLocal();
      double v=GlobalVariableGet(n);
      if((v==0 || now-v>10 || v-now>10) && GlobalVariableSetOnCondition(n,now,v)) return(true);
      Sleep(20);
     }
   return(false);
  }

void TradeUnlock()
  {
   if(!(bool)MQLInfoInteger(MQL_TESTER)) GlobalVariableSet(LockName(),0);
  }

void Execute(int i)
  {
   LeanCalc(g_set[i]);
   SSetup s=g_set[i];
   double money=0,pct=0;
   double lot=CalcLot(s.risk,s.riskMul,money,pct);
   if(lot<=0) { Skip(i,"vốn không đủ cho lot tối thiểu ở mức rủi ro đã đặt"); return; }
   double minStop=SymbolInfoInteger(_Symbol,SYMBOL_TRADE_STOPS_LEVEL)*_Point;
   if(s.risk<=minStop) { Skip(i,"SL gần hơn mức tối thiểu của sàn"); return; }
   s.lot=lot; s.riskMoney=money;
   // hai biểu đồ có thể có tín hiệu cùng lúc: xếp hàng, rồi xét lại tổng rủi ro ngay trước khi gửi
   if(!TradeLock()) { Skip(i,"biểu đồ khác đang gửi lệnh"); return; }
   if(InpMaxOpenRisk>0 && OpenRiskPct()+pct>InpMaxOpenRisk+0.0001) { TradeUnlock(); Skip(i,"tổng rủi ro đang mở trên các biểu đồ vượt mức"); return; }
   // comment lệnh hiện ngay trong báo cáo MT5: nhãn | mô hình | số điều kiện SMC và ICT đủ trên 5
   string cm=LeanName(s.lean)+" | "+(s.type>=16?SmcName(s.type-15):(s.type>=10?PairName():"TTFM C"+IntegerToString(s.type)))+" | S"+IntegerToString(Bits(s.smc))+" I"+IntegerToString(Bits(s.ict));
   bool ok=false;
   double bid=SymbolInfoDouble(_Symbol,SYMBOL_BID);
   double ask=SymbolInfoDouble(_Symbol,SYMBOL_ASK);
   bool market=(MarketEntry(s) || (s.dir>0?s.entry>=ask:s.entry<=bid));
   if(market)
      ok=(s.dir>0?g_trade.Buy(lot,_Symbol,0,s.sl,s.tp,cm):g_trade.Sell(lot,_Symbol,0,s.sl,s.tp,cm));
   else
      ok=(s.dir>0?g_trade.BuyLimit(lot,s.entry,_Symbol,s.sl,s.tp,ORDER_TIME_GTC,0,cm)
                 :g_trade.SellLimit(lot,s.entry,_Symbol,s.sl,s.tp,ORDER_TIME_GTC,0,cm));
   uint rc=g_trade.ResultRetcode();
   if(!ok || (rc!=TRADE_RETCODE_DONE && rc!=TRADE_RETCODE_PLACED && rc!=TRADE_RETCODE_DONE_PARTIAL))
     {
      TradeUnlock();
      Skip(i,"sàn từ chối lệnh, mã "+IntegerToString((int)rc));
      return;
     }
   s.decided=true;
   s.ticket=g_trade.ResultOrder();
   s.state=(market?ST_OPEN:ST_LIMIT);
   s.tOpen=TimeCurrent();
   string fill="";
   if(market)
     {
      s.posId=FindPosition(s.ticket);
      for(int k=0;k<25 && s.posId==0 && !(bool)MQLInfoInteger(MQL_TESTER);k++) { Sleep(20); s.posId=FindPosition(s.ticket); }   // vị thế có thể hiện chậm
      if(s.posId==0) s.posId=s.ticket;
      else
        {
         double real=PositionGetDouble(POSITION_PRICE_OPEN);
         double plan=s.entry, risk0=s.risk;
         if(real>0) { s.entry=real; s.risk=MathAbs(s.entry-s.sl); }
         double vol=PositionGetDouble(POSITION_VOLUME);
         if(vol>0 && MathAbs(vol-s.lot)>1e-8) { s.riskMoney*=vol/s.lot; money=s.riskMoney; pct*=vol/s.lot; s.lot=vol; }          // sàn chỉ khớp một phần
         // R vẫn chia cho số tiền dự kiến lúc đặt cược, để trượt giá hiện ra như một khoản phí chứ không bị giấu đi
         if(real>0 && risk0>0) fill=" Khớp "+P(real)+", trượt "+DoubleToString(s.dir*(real-plan)/risk0,2)+"R.";
        }
      g_dayTrades++;
     }
   TradeUnlock();
   g_set[i]=s;
   string t=TextAnalysis(s,(market?"VÀO LỆNH ":"ĐẶT LIMIT ")+DirName(s.dir)+", rủi ro "+DoubleToString(pct,2)+"% ("+DoubleToString(money,2)+" "+AccountInfoString(ACCOUNT_CURRENCY)+")."+fill);
   AppendFile(g_fileTxt,t);
   CsvAnalysis(s,market?"VAOLENH":"LIMIT");
   AddKnown(s.id);
   g_lastText=t;
   DrawSetup(s);
   Print(s.id,market?" vao lenh ":" dat limit ",LotStr(lot)," lot, SL ",P(s.sl),", TP ",(s.tp>0?P(s.tp):"khong dat"));
  }

// Tìm vị thế của EA, trả về identifier; vị thế tìm được đang ở trạng thái đã chọn
ulong FindPosition(ulong order)
  {
   for(int i=PositionsTotal()-1;i>=0;i--)
     {
      ulong tk=PositionGetTicket(i);
      if(tk==0) continue;
      if(PositionGetString(POSITION_SYMBOL)!=_Symbol || PositionGetInteger(POSITION_MAGIC)!=g_magic) continue;
      ulong id=(ulong)PositionGetInteger(POSITION_IDENTIFIER);
      if(order==0 || id==order || tk==order) return(id);
     }
   return(0);
  }

//+------------------------------------------------------------------+
//| XỬ LÝ SETUP SAU MỖI NẾN KHUNG NHỎ                                 |
//+------------------------------------------------------------------+
void ProcessSetups(SBar &b,datetime nyEnd)
  {
   for(int i=0;i<g_nSet;i++)
     {
      UpdateShadow(i,b);
      if(g_set[i].state==ST_DONE || g_set[i].state==ST_OPEN) continue;
      int d=g_set[i].dir;
      bool broken=(d>0?b.l<g_set[i].swing:b.h>g_set[i].swing);
      bool expired=(g_set[i].htfPassed>=1);

      if(g_set[i].state==ST_LIMIT)
        {
         if(!g_live) continue;
         if(FindPosition(g_set[i].ticket)!=0) continue;           // đã khớp, ManageOpen sẽ nhận
         if(broken || expired || NewsBlocked())
           {
            if(g_trade.OrderDelete(g_set[i].ticket))
              {
               g_set[i].reason=(broken?"limit bị hủy: mất swing":(expired?"limit hết hạn, giá không hồi về":"hủy limit vì tin mạnh"));
               g_set[i].state=ST_DONE;
               AppendFile(g_fileTxt,"HỦY LIMIT "+g_set[i].id+": "+g_set[i].reason+" ("+TStr(TimeCurrent())+").\r\n");
              }
           }
         continue;
        }
      if(!g_live)
        {
         // đang nạp lịch sử: chỉ giữ những setup còn hiệu lực
         if(broken || expired) { g_set[i].state=ST_DONE; continue; }
         if(g_set[i].state==ST_WAIT_CISD) TryCISD(i,b);
         if(g_set[i].state==ST_READY && (!InpUseKillzone || InKZ(nyEnd)) && !IsFridayStop(nyEnd)) g_set[i].barsReady++;
         continue;
        }
      if(g_set[i].state==ST_WAIT_CISD)
        {
         if(broken || expired) { g_set[i].state=ST_DONE; continue; } // chưa có CISD: chưa đủ để gọi là một phân tích
         if(!TryCISD(i,b)) continue;
        }
      if(g_set[i].state!=ST_READY) continue;

      if(!g_set[i].scored)
        {
         g_set[i].scored=true;
         g_set[i].fvg=HasFVG(g_set[i]);
         g_set[i].session=SessionName(nyEnd);
         CalcScore(g_set[i],nyEnd);
        }
      if(broken)
        {
         if(g_set[i].risk<=0) PlanLevels(g_set[i]);
         g_set[i].risk=0;                                          // không theo dõi ảo vì swing đã mất
         Skip(i,"mất swing trước khi vào lệnh");
         continue;
        }
      bool timeOk=(!InpUseKillzone || InKZ(nyEnd));
      if(IsFridayStop(nyEnd)) timeOk=false;
      PlanLevels(g_set[i]);
      if(!timeOk)
        {
         // lưu kế hoạch ở lần sẵn sàng đầu tiên để theo dõi ảo nếu hết hạn
         if(expired || !WillReachKZ(nyEnd)) Skip(i,"ngoài killzone");
         continue;
        }
      if(expired) { Skip(i,"hết hạn"); continue; }
      g_set[i].session=SessionName(nyEnd);
      if(NewsBlocked()) continue;                                 // đợi qua tin, vẫn còn hạn thì xét lại
      string why=CheckFilters(g_set[i]);
      if(why!="") { Skip(i,why); continue; }
      Execute(i);
     }
   CompactSetups();
  }

// Giờ nghỉ của vàng: 17:00-18:00 mỗi ngày và từ 17:00 thứ Sáu tới 18:00 Chủ nhật
bool IsMarketBreak(datetime ny)
  {
   MqlDateTime d;
   TimeToStruct(ny,d);
   if(d.day_of_week==6) return(true);
   if(d.day_of_week==5 && d.hour>=17) return(true);
   if(d.day_of_week==0 && d.hour<18) return(true);
   return(d.hour==17);
  }

// Trong nến khung lớn kế tiếp (nến 3 hoặc nến 4) còn killzone nào không
bool WillReachKZ(datetime ny)
  {
   long t=(long)ny;
   int guard=0;
   while(IsMarketBreak((datetime)t) && guard<6000) { t+=g_tfSec; guard++; }
   long key=HtfKey((datetime)t);
   while(HtfKey((datetime)t)==key)
     {
      if(InKZ((datetime)t) && !IsFridayStop((datetime)t) && !IsMarketBreak((datetime)t)) return(true);
      t+=g_tfSec;
     }
   return(false);
  }

bool TryCISD(int i,SBar &b)
  {
   int d=g_set[i].dir;
   bool brk=(d>0?b.c>g_set[i].cisd:b.c<g_set[i].cisd);
   if(!brk) return(false);
   g_set[i].cisdOk=true;
   g_set[i].nyCisd=b.ny;
   g_set[i].cisdInC2=false;
   g_set[i].state=ST_READY;
   return(true);
  }

void CompactSetups()
  {
   int k=0;
   for(int i=0;i<g_nSet;i++)
     {
      bool drop=(g_set[i].state==ST_DONE && (g_set[i].shState==SH_NONE || g_set[i].shState==SH_DONE));
      if(drop) continue;
      if(k!=i) g_set[k]=g_set[i];
      k++;
     }
   g_nSet=k;
  }

//+------------------------------------------------------------------+
//| LỆNH ẢO: theo dõi setup đã bỏ qua để chấm bộ lọc                  |
//+------------------------------------------------------------------+
void UpdateShadow(int i,SBar &b)
  {
   int st=g_set[i].shState;
   if(st!=SH_WAITFILL && st!=SH_OPEN) return;
   if(b.t<g_set[i].shOpen) return;
   int d=g_set[i].dir;
   double sp=SpreadNow();
   if(g_set[i].type>=10 && st==SH_OPEN && (g_set[i].type==15?FixOver(d,g_set[i].shOpen,b.t):DayKey(b.ny)!=DayKey(ToNY(g_set[i].shOpen))))
     {
      double r0=MathAbs(g_set[i].shEntry-g_set[i].shSL);
      double p0=(d>0?b.o:b.o+sp);
      g_set[i].shState=SH_DONE;
      if(r0>0) Finish(i,false,d*(p0-g_set[i].shEntry)/r0,g_set[i].shEntry,p0,g_set[i].shOpen,g_set[i].type==15?(d>0?"tới giờ chốt Tokyo":"hết giờ giữ"):"sang phiên mới",g_set[i].shMfe,g_set[i].shMae);
      return;
     }
   double hi=(d>0?b.h:b.h+sp);
   double lo=(d>0?b.l:b.l+sp);
   if(st==SH_WAITFILL)
     {
      bool fill=(d>0?b.l+sp<=g_set[i].shEntry:b.h>=g_set[i].shEntry);
      if(!fill)
        {
         if(g_set[i].htfPassed>=1) g_set[i].shState=SH_DONE;
         return;
        }
      g_set[i].shState=SH_OPEN;
     }
   double risk=MathAbs(g_set[i].shEntry-g_set[i].shSL);
   if(risk<=0) { g_set[i].shState=SH_DONE; return; }
   double fav=(d>0?hi-g_set[i].shEntry:g_set[i].shEntry-lo)/risk;
   double adv=(d>0?lo-g_set[i].shEntry:g_set[i].shEntry-hi)/risk;
   double stR=(g_set[i].type>=10?StopR(g_set[i].type,g_set[i].shMfe):-1.0);
   double stP=g_set[i].shEntry+d*stR*risk;
   if(stR>-1.0 && (d>0?lo<=stP:hi>=stP))
     {
      double op=(d>0?b.o:b.o+sp);
      if(d>0?op<stP:op>stP) stP=op;                                 // mở cửa đã vượt qua SL
      g_set[i].shState=SH_DONE;
      Finish(i,false,d*(stP-g_set[i].shEntry)/risk,g_set[i].shEntry,stP,g_set[i].shOpen,g_set[i].type==12 && InpNoiseTrail>0?"SL chạy theo":"SL về entry",g_set[i].shMfe,g_set[i].shMae);
      return;
     }
   bool sl=(d>0?lo<=g_set[i].shSL:hi>=g_set[i].shSL);
   bool tp=(g_set[i].shTP>0 && (d>0?hi>=g_set[i].shTP:lo<=g_set[i].shTP));
   if(!sl) g_set[i].shMfe=MathMax(g_set[i].shMfe,fav);
   g_set[i].shMae=MathMin(g_set[i].shMae,adv);
   if(sl)      // cùng nến chạm cả hai thì tính là thua
     {
      g_set[i].shState=SH_DONE;
      Finish(i,false,-1.0,g_set[i].shEntry,g_set[i].shSL,g_set[i].shOpen,"SL",g_set[i].shMfe,MathMax(g_set[i].shMae,-1.0));
     }
   else if(tp)
     {
      g_set[i].shState=SH_DONE;
      double R=MathAbs(g_set[i].shTP-g_set[i].shEntry)/risk;
      Finish(i,false,R,g_set[i].shEntry,g_set[i].shTP,g_set[i].shOpen,"TP",R,g_set[i].shMae);
     }
   else if(g_set[i].type>=10 && IsDayExit((datetime)((long)b.ny+g_tfSec)))
     {
      g_set[i].shState=SH_DONE;
      double px=(d>0?b.c:b.c+sp);
      Finish(i,false,d*(px-g_set[i].shEntry)/risk,g_set[i].shEntry,px,g_set[i].shOpen,"cuối phiên",g_set[i].shMfe,g_set[i].shMae);
     }
  }

//+------------------------------------------------------------------+
//| QUẢN LÝ LỆNH ĐANG MỞ                                              |
//+------------------------------------------------------------------+
void ManageOpen()
  {
   for(int i=0;i<g_nSet;i++)
     {
      if(g_set[i].state==ST_LIMIT)
        {
         ulong id=FindPosition(g_set[i].ticket);
         if(id!=0)
           {
            g_set[i].posId=id;
            g_set[i].state=ST_OPEN;
            g_set[i].entry=PositionGetDouble(POSITION_PRICE_OPEN);
            g_set[i].risk=MathAbs(g_set[i].entry-g_set[i].sl);
            g_set[i].tOpen=TimeCurrent();
            g_dayTrades++;
            AppendFile(g_fileTxt,"KHỚP LIMIT "+g_set[i].id+" tại "+P(g_set[i].entry)+" ("+TStr(TimeCurrent())+").\r\n");
           }
         else if(!OrderSelect(g_set[i].ticket))
           {
            // khớp và đóng ngay giữa hai tick
            if(HistorySelectByPosition(g_set[i].ticket) && HistoryDealsTotal()>=2)
              { g_set[i].posId=g_set[i].ticket; g_set[i].state=ST_OPEN; g_dayTrades++; }
           }
        }
      if(g_set[i].state!=ST_OPEN) continue;
      ulong pid=FindPosition(g_set[i].posId);
      if(pid==0)
        {
         // ngay sau khi gửi lệnh, vị thế có thể chưa kịp hiện
         if(TimeCurrent()-g_set[i].tOpen<5 && !HistoryHasExit(g_set[i].posId)) continue;
         CloseOut(i);
         continue;
        }
      double px=PositionGetDouble(POSITION_PRICE_CURRENT);
      double r=(g_set[i].risk>0?g_set[i].dir*(px-g_set[i].entry)/g_set[i].risk:0);
      g_set[i].mfe=MathMax(g_set[i].mfe,r);
      g_set[i].mae=MathMin(g_set[i].mae,r);
      ulong tk=(ulong)PositionGetInteger(POSITION_TICKET);
      if(PositionGetDouble(POSITION_TP)<=0 && g_set[i].tp>0 && g_set[i].dir*(g_set[i].tp-px)>0 && TimeCurrent()>=g_slRetry)
        {
         if(!g_trade.PositionModify(tk,PositionGetDouble(POSITION_SL),g_set[i].tp)) g_slRetry=(datetime)((long)TimeCurrent()+10);
         if(!PositionSelectByTicket(tk)) continue;
        }
      double stR=StopR(g_set[i].type,g_set[i].mfe);
      if(stR>-1.0 && g_set[i].risk>0 && TimeCurrent()>=g_slRetry)
        {
         double nsl=NormalizeDouble(g_set[i].entry+g_set[i].dir*stR*g_set[i].risk,_Digits);
         double cur=PositionGetDouble(POSITION_SL);
         double gain=(cur>0?g_set[i].dir*(nsl-cur)/g_set[i].risk:1.0);
         bool room=(g_set[i].dir*(px-nsl)>SymbolInfoInteger(_Symbol,SYMBOL_TRADE_STOPS_LEVEL)*_Point);
         if(!g_set[i].beDone && cur>0 && gain<=0.001) g_set[i].beDone=true;                  // SL đã ở đó, ví dụ sau khi khởi động lại
         else if(room && gain>=(g_set[i].beDone?0.05:0.001))                                 // chỉ dời theo hướng có lợi
           {
            if(g_trade.PositionModify(tk,nsl,PositionGetDouble(POSITION_TP))) g_set[i].beDone=true;
            else g_slRetry=(datetime)((long)TimeCurrent()+10);
           }
        }
      if(InpMaxHoldHTF>0 && g_set[i].heldHTF>=InpMaxHoldHTF) CloseAll("hết hạn giữ");
     }
  }

bool HistoryHasExit(ulong posId)
  {
   if(!HistorySelectByPosition(posId)) return(false);
   for(int k=0;k<HistoryDealsTotal();k++)
     {
      ulong dl=HistoryDealGetTicket(k);
      if(dl!=0 && HistoryDealGetInteger(dl,DEAL_ENTRY)!=DEAL_ENTRY_IN) return(true);
     }
   return(false);
  }

void CloseOut(int i)
  {
   // lịch sử lệnh đôi khi cập nhật chậm hơn vị thế: chờ thêm vài tick để không ghi sai kết quả
   if(!HistoryHasExit(g_set[i].posId) && g_set[i].closeTry<200) { g_set[i].closeTry++; return; }
   double profit=0;
   double px=0;
   double vol=0;
   string how="đóng";
   if(HistorySelectByPosition(g_set[i].posId))
     {
      for(int k=0;k<HistoryDealsTotal();k++)
        {
         ulong dl=HistoryDealGetTicket(k);
         if(dl==0) continue;
         profit+=HistoryDealGetDouble(dl,DEAL_PROFIT)+HistoryDealGetDouble(dl,DEAL_SWAP)+HistoryDealGetDouble(dl,DEAL_COMMISSION);
         if(HistoryDealGetInteger(dl,DEAL_ENTRY)==DEAL_ENTRY_IN) continue;
         px=HistoryDealGetDouble(dl,DEAL_PRICE);
         vol+=HistoryDealGetDouble(dl,DEAL_VOLUME);
         long rs=HistoryDealGetInteger(dl,DEAL_REASON);
         if(rs==DEAL_REASON_SL)      how=(g_set[i].beDone?(g_set[i].type==12 && InpNoiseTrail>0?"SL chạy theo":"SL về entry"):"SL");
         else if(rs==DEAL_REASON_TP) how="TP";
         else                        how=g_closeWhy;
        }
     }
   if(vol>0 && g_set[i].lot>0 && MathAbs(vol-g_set[i].lot)>1e-8) { g_set[i].riskMoney*=vol/g_set[i].lot; g_set[i].lot=vol; }   // lệnh chờ khớp một phần
   double R=(g_set[i].riskMoney>0?profit/g_set[i].riskMoney:0);
   if(how=="TP") g_set[i].mfe=MathMax(g_set[i].mfe,R);
   g_set[i].state=ST_DONE;
   g_set[i].shState=SH_DONE;
   Finish(i,true,R,g_set[i].entry,px,g_set[i].tOpen,how,g_set[i].mfe,g_set[i].mae);
  }

//+------------------------------------------------------------------+
//| HIỂN THỊ                                                          |
//+------------------------------------------------------------------+
void HLine(string name,double price,color c)
  {
   string n="TTFM_"+name;
   if(ObjectFind(0,n)<0) ObjectCreate(0,n,OBJ_HLINE,0,0,price);
   ObjectSetDouble(0,n,OBJPROP_PRICE,price);
   ObjectSetInteger(0,n,OBJPROP_COLOR,c);
   ObjectSetInteger(0,n,OBJPROP_STYLE,STYLE_DOT);
  }

void DrawSetup(SSetup &s)
  {
   if(!InpDrawLevels || (bool)MQLInfoInteger(MQL_OPTIMIZATION)) return;
   HLine("CISD",s.cisd,clrDodgerBlue);
   HLine("SWING",s.type==12 || s.type==15?s.sl:s.swing,clrTomato);
   if(s.tp>0) HLine("TP",s.tp,clrMediumSeaGreen);
   // nhãn đứng tại điểm vào lệnh, giữ lại cả sau khi gỡ bot
   string n="NHAN_"+s.id;
   ObjectCreate(0,n,OBJ_TEXT,0,TimeCurrent(),s.entry);
   ObjectSetString(0,n,OBJPROP_TEXT,LeanName(s.lean)+(s.dir>0?" mua":" ban"));
   ObjectSetInteger(0,n,OBJPROP_COLOR,s.lean==1?clrDeepSkyBlue:clrOrange);
   ObjectSetInteger(0,n,OBJPROP_FONTSIZE,9);
   ObjectSetInteger(0,n,OBJPROP_ANCHOR,s.dir>0?ANCHOR_LEFT_UPPER:ANCHOR_LEFT_LOWER);
  }

void UpdatePanel()
  {
   if(!InpShowPanel || (bool)MQLInfoInteger(MQL_OPTIMIZATION)) return;
   string t="TTFM MemoryBot | "+_Symbol+" "+PairName()+"\n";
   t+="Gio New York: "+TStr(ToNY(TimeCurrent()))+(InKZ(ToNY(TimeCurrent()))?"  [KILLZONE]":"")+"\n";
   if(g_pair==PAIR_ICT_10H)
      t+="Phien truoc: dinh "+P(g_iPrevH)+", day "+P(g_iPrevL)+" | nua dem "+P(g_iMid)+" | da quet: "+(g_ictS.tkDay||g_ictS.tkWeek?"dinh ":"")+(g_ictB.tkDay||g_ictB.tkWeek?"day":"")+"\n";
   if(g_pair==PAIR_ASIA)
      t+="Vung A: dinh "+P(g_asH)+", day "+P(g_asL)+(g_asUsed?" | hom nay da pha":(g_asArm?" | dang cho pha":" | chua xong"))+"\n";
   if(g_pair==PAIR_NOISE)
      t+="Vung nhieu: "+P(g_nzDn)+" - "+P(g_nzUp)+" (moc "+TStr(g_nzMark)+" NY)"+(g_nzDone?" | hom nay da co tin hieu":"")+"\n";
   if(g_pair==PAIR_PREOPEN)
      t+="Vung truoc gio mo cua: "+P(g_pmL)+" - "+P(g_pmH)+(g_pmUsed?" | hom nay da pha":(g_pmArm?" | dang cho nen M1 dong ngoai":" | chua xong"))+"\n";
   if(g_pair==PAIR_FIX)
     {
      datetime j=ToJST(TimeCurrent());
      int nd=FixDay((long)j/86400);
      t+="Gio Tokyo: "+TStr(j)+(nd>0?" | hom nay la ngay thanh toan "+IntegerToString(nd):" | hom nay khong giao dich")+"\n";
     }
   if(g_pair==PAIR_SMC)
      t+="SMC: M5 "+ZWord(0)+" | M15 "+ZWord(1)+" | H1 "+ZWord(2)+" | ngay truoc "+P(g_pdL)+" - "+P(g_pdH)+" | cho FVG: "+IntegerToString(g_nPend)+"\n";
   if(InpSizing==SIZE_KELLY)
     {
      SKelly k;
      KellyNow(k);
      if(k.ok) t+="Von: Kelly "+DoubleToString(k.pct,2)+"% moi lenh | loi the "+DoubleToString(k.mu,3)+"R ("+IntegerToString(k.n)+" ket qua) | con duoc lo "+DoubleToString(k.bank,0)+(k.n>=30 && k.z<-2.0?" | CANH BAO: kem hon han so do goc, nen tam dung bieu do nay":"")+"\n";
     }
   if(IsDayPair()) t+="CRT: D1 "+CrtCode(g_cD1)+" | H4 "+CrtCode(g_cH4)+" | H1 "+CrtCode(g_cH1)+" | ABS M15: KL x"+DoubleToString(g_abRatio,1)+(AbsNow()>0?" ban bi hap thu":(AbsNow()<0?" mua bi hap thu":""))+"\n";
   if(IsDayPair()) t+="Thoat lenh: "+ExitName()+"\n";
   t+="Bias: "+BiasName(g_biasNow)+" - "+g_biasRule+"\n";
   int n1,w1,n2,w2;
   double r1,r2;
   LeanStats(1,n1,w1,r1); LeanStats(2,n2,w2,r2);
   t+="Lenh that: SMC "+IntegerToString(n1)+" ("+DoubleToString(r1,1)+"R) | ICT "+IntegerToString(n2)+" ("+DoubleToString(r2,1)+"R)\n";
   t+="Setup dang theo doi: "+IntegerToString(g_nSet)+" | Bo nho: "+IntegerToString(g_nMem)+" ket qua\n";
   t+="Lenh hom nay: "+IntegerToString(g_dayTrades)+"/"+IntegerToString(InpMaxTradesDay)+(g_locked?" | DANG KHOA: "+g_lockReason:"")+"\n";
   Comment(t);
  }

//+------------------------------------------------------------------+
//| NẠP NẾN                                                           |
//+------------------------------------------------------------------+
// Số ngày lịch sử cần nạp, không vượt quá "Max bars in chart" của MT5
int HistDays()
  {
   int days=(g_pair==PAIR_D1_H1?60:(g_pair==PAIR_NOISE || (InpExit!=EXIT_METHOD && IsDayPair())?120:(g_pair==PAIR_ASIA || g_pair==PAIR_PREOPEN || g_pair==PAIR_FIX || g_pair==PAIR_SMC || g_pair==PAIR_ICT_10H?45:21)));
   int mb=(int)TerminalInfoInteger(TERMINAL_MAXBARS);
   if(mb>0) days=(int)MathMin(days,MathMax(14.0,0.9*mb*g_tfSec/86400.0*1.4));   // 1,4: năm ngày giao dịch trong bảy ngày
   return(days);
  }

void PullBars(datetime upTo)
  {
   if(g_lastDone<=0) g_lastDone=(datetime)((long)upTo-(long)HistDays()*86400);
   MqlRates r[];
   ArraySetAsSeries(r,false);
   int n=CopyRates(_Symbol,g_tf,(datetime)((long)g_lastDone+1),upTo,r);
   if(n<=0) return;
   for(int i=0;i<n;i++)
     {
      if(r[i].time<=g_lastDone) continue;
      g_live=(i==n-1);
      g_lastDone=r[i].time;
      FeedBar(r[i]);
     }
  }

//+------------------------------------------------------------------+
//| SỰ KIỆN MT5                                                       |
//+------------------------------------------------------------------+
int OnInit()
  {
   g_pair=InpPair;
   if(InpPair==PAIR_AUTO) g_pair=(IsNas()?PAIR_NOISE:(IsUSIndex()?PAIR_ICT_10H:(NameHas("EURJPY,GBPJPY")?PAIR_FIX:(NameHas("EURUSD")?PAIR_SMC:PAIR_ASIA))));
   g_magic=InpMagic+(g_pair==PAIR_ASIA?100:(g_pair==PAIR_NOISE?200:(g_pair==PAIR_CRT_ABS?300:(g_pair==PAIR_PREOPEN?400:(g_pair==PAIR_FIX?500:(g_pair==PAIR_SMC?600:0))))));   // hai mô hình trên cùng một mã không nhận nhầm lệnh của nhau
   if(g_pair==PAIR_H4_M15)      g_tf=PERIOD_M15;
   else if(g_pair==PAIR_H1_M5)  g_tf=PERIOD_M5;
   else if(g_pair==PAIR_D1_H1)  g_tf=PERIOD_H1;
   else if(g_pair==PAIR_PREOPEN || g_pair==PAIR_FIX || g_pair==PAIR_SMC) g_tf=PERIOD_M1;
   else if(IsDayPair())          g_tf=PERIOD_M3;
   else                          g_tf=PERIOD_M1;
   g_tfSec=PeriodSeconds(g_tf);
   if(InpRiskPct<=0 || InpRiskPct>5) { Print("InpRiskPct phai trong khoang 0-5"); return(INIT_PARAMETERS_INCORRECT); }
   if(InpTP_R<=0) { Print("InpTP_R phai > 0"); return(INIT_PARAMETERS_INCORRECT); }

   g_trade.SetExpertMagicNumber(g_magic);
   g_trade.SetDeviationInPoints(InpSlippage);
   g_trade.SetTypeFillingBySymbol(_Symbol);

   g_tzMode=InpServerTZ;
   if(InpServerTZ==TZ_AUTO)
     {
      long off=(long)TimeTradeServer()-(long)TimeGMT();
      int h=(int)MathRound(off/3600.0);
      g_tzMode=(h==2 || h==3)?TZ_EET_US:TZ_GMT0;
      if((bool)MQLInfoInteger(MQL_TESTER)) { g_tzMode=TZ_GMT0; Print("Strategy Tester: gia dinh server GMT+0 (Exness). Broker khac hay chon InpServerTZ."); }
      else if(h!=0 && h!=2 && h!=3) Print("CANH BAO: server lech GMT ",IntegerToString(h)," gio, hay dat InpServerTZ=TZ_MANUAL va InpManualTZ");
     }
   ParseKZ(InpKZ_London,0);
   ParseKZ(InpKZ_NewYork,1);
   ParseKZ(InpKZ_Extra,2);
   string iw[];
   if(StringSplit(InpIctWindow,'-',iw)==2 && ParseHM(iw[0])>=0 && ParseHM(iw[1])>ParseHM(iw[0])) { g_ictA=ParseHM(iw[0]); g_ictZ=ParseHM(iw[1]); }
   else if(g_pair==PAIR_ICT_10H) { Print("InpIctWindow sai dinh dang, vi du 10:00-11:00"); return(INIT_PARAMETERS_INCORRECT); }
   int iout=ParseHM(InpDayExit);
   if(iout>0) g_dayOut=iout;
   if(StringSplit(InpAsiaRange,'-',iw)==2 && ParseHM(iw[0])>=0 && ParseHM(iw[1])>=0 && Rel(ParseHM(iw[1]))>Rel(ParseHM(iw[0]))) { g_asA=Rel(ParseHM(iw[0])); g_asZ=Rel(ParseHM(iw[1])); }
   else if(g_pair==PAIR_ASIA) { Print("InpAsiaRange sai dinh dang, vi du 20:00-00:00"); return(INIT_PARAMETERS_INCORRECT); }
   if(ParseHM(InpAsiaLast)>=0) g_asLast=Rel(ParseHM(InpAsiaLast));
   if(StringSplit(InpPreRange,'-',iw)==2 && ParseHM(iw[0])>=0 && ParseHM(iw[1])>ParseHM(iw[0]) && ParseHM(InpPreLast)>ParseHM(iw[1])) { g_pmA=ParseHM(iw[0]); g_pmZ=ParseHM(iw[1]); g_pmLast=ParseHM(InpPreLast); }
   else if(g_pair==PAIR_PREOPEN) { Print("InpPreRange / InpPreLast sai dinh dang, vi du 08:30-09:30 va 11:00"); return(INIT_PARAMETERS_INCORRECT); }
   if(ParseHM(InpFixEnd)>600 && ParseHM(InpFixEnd)<1440) g_fxEnd=ParseHM(InpFixEnd);
   else if(g_pair==PAIR_FIX) { Print("InpFixEnd sai dinh dang, vi du 15:00 (gio Tokyo)"); return(INIT_PARAMETERS_INCORRECT); }
   if(g_pair==PAIR_FIX && (InpFixBuySL<=0 || InpFixSellSL<=0)) { Print("InpFixBuySL, InpFixSellSL phai > 0"); return(INIT_PARAMETERS_INCORRECT); }
   if(g_pair==PAIR_SMC && !SmcInputs()) return(INIT_PARAMETERS_INCORRECT);
   if(InpKellyFrac<=0 || InpKellyFrac>1.5 || InpKellyMaxPct<=0 || InpKellyMaxPct>5) { Print("InpKellyFrac phai trong khoang 0-1.5, InpKellyMaxPct trong khoang 0-5"); return(INIT_PARAMETERS_INCORRECT); }
   Print("Mo hinh: ",PairName(),", magic ",IntegerToString(g_magic),", ",ExitName());
   if(InpPair==PAIR_AUTO && NameHas("USDJPY")) Print("Luu y: AUTO tren USDJPY la mo hinh PHA VUNG A. Muon chay gio chot Tokyo thi mo them bieu do USDJPY voi InpPair = PAIR_FIX.");
   g_slRetry=0; g_closeRetry=0;
   if(InpTPMinR<=0 || InpTPAsia<0 || InpTPNoise<0 || InpTPPre<0 || InpTPIct<0 || InpTPFixBuy<0 || InpTPFixSell<0 || InpTPSmc1<0 || InpTPSmc3<0 || InpTPCrt<0)
     { Print("InpTPMinR phai > 0, cac muc TP khac phai >= 0"); return(INIT_PARAMETERS_INCORRECT); }
   if(InpLiqMinR<InpTPMinR || InpLiqMaxADR<=0 || InpLiqDays<5 || InpLiqDays>80 || InpLiqH1<0 || InpLiqH1>900)
     { Print("InpLiqMinR phai >= InpTPMinR, InpLiqMaxADR > 0, InpLiqDays 5-80, InpLiqH1 0-900"); return(INIT_PARAMETERS_INCORRECT); }
   if(InpPreSL<0 || InpPreBE_R<0) { Print("InpPreSL, InpPreBE_R phai >= 0"); return(INIT_PARAMETERS_INCORRECT); }
   if(InpBE_R<0 || InpBE_Off<0 || InpNoiseTrail<0) { Print("InpBE_R, InpBE_Off, InpNoiseTrail phai >= 0"); return(INIT_PARAMETERS_INCORRECT); }
   g_short=(SessionLeft()==-2?"":ShortDays());
   if(g_short!="")
     {
      Print("CANH BAO: lich phien cua san dang bi rut ngan (nghi le): ",g_short);
      if((bool)MQLInfoInteger(MQL_TESTER)) Print("Strategy Tester dung lich nay cho CA giai doan backtest nen se thieu lenh. Hay chay lai khi lich tro ve binh thuong.");
     }
   if(IsDayPair() && InpTestedOnly && !IsTested()) Print(PairName(),": ",_Symbol," chua duoc kiem chung, bot chi ghi phan tich va lenh ao");
   if(g_pair==PAIR_CRT_ABS && !InpCrtReal) Print("CRT+ABS: dang chay thu, chi ghi phan tich va lenh ao (InpCrtReal = false)");
   if(InpAbsVol<=0) { Print("InpAbsVol phai > 0"); return(INIT_PARAMETERS_INCORRECT); }
   int fm=ParseHM(InpFridayTime);
   if(fm>0) g_friMin=fm;

   string pre=((bool)MQLInfoInteger(MQL_TESTER)?"TEST_":"")+_Symbol+"_"+PairName()+"_"+IntegerToString(g_magic)+(InpExit==EXIT_LIQ_HOLD?"_deyen":(InpExit==EXIT_LIQ_MANAGE?"_thanhkhoan":""));   // mỗi cách thoát lệnh có bộ nhớ riêng
   FolderCreate("TTFM",InpCommonFolder?FILE_COMMON:0);
   g_fileTxt="TTFM\\"+pre+"_nhatky.txt";
   g_fileCsv="TTFM\\"+pre+"_dulieu.csv";
   if((bool)MQLInfoInteger(MQL_TESTER))
     {
      FileDelete(g_fileTxt,InpCommonFolder?FILE_COMMON:0);
      FileDelete(g_fileCsv,InpCommonFolder?FILE_COMMON:0);
     }
   LoadMemory();
   if(g_nKnown==0 && g_nMem==0)
     {
      AppendFile(g_fileCsv,"#PHANTICH;id;mau;gio_server;gio_NY;quyet_dinh;ly_do;bias;diem;quet_muc_lon;cisd_trong_nen;fvg;discount;c1_dinh;c1_day;c2_mo;c2_dinh;c2_day;c2_dong;cisd;entry;sl;tp;lot;ticket;loai;crt_abs;rui_ro_usd;nhan;dieu_kien_smc;dieu_kien_ict;moc_tp\r\n");
      AppendFile(g_fileCsv,"#KETQUA;id;mau;R;that_ao;gio_vao;gio_ra;entry;gia_thoat;cach_thoat;mfe_R;mae_R;diem;ly_do_bo_qua;nhan\r\n");
     }

   // vốn gốc được giữ lại qua các lần khởi động
   string gv="TTFM_BASE_"+IntegerToString(AccountInfoInteger(ACCOUNT_LOGIN))+"_"+IntegerToString(g_magic);
   if(InpStartBalance>0) g_baseBal=InpStartBalance;
   else if(!(bool)MQLInfoInteger(MQL_TESTER) && GlobalVariableCheck(gv)) g_baseBal=GlobalVariableGet(gv);
   else { g_baseBal=AccountInfoDouble(ACCOUNT_BALANCE); GlobalVariableSet(gv,g_baseBal); }

   g_nBars=0; g_nHtf=0; g_nBias=0; g_nWeek=0; g_nSet=0;
   g_iN=0; g_iDay=0; g_iMid=0; g_iPrevH=0; g_iPrevL=0;
   IctReset(g_ictS); IctReset(g_ictB);
   DayModelReset();
   g_hasH=false; g_hasB=false; g_hasW=false; g_atr=0; g_lastBar=0; g_locked=false; g_dayKey=0;
   // nạp lịch sử để có bias và mức thanh khoản ngay khi gắn EA
   datetime cur=iTime(_Symbol,g_tf,0);
   if(cur>0)
     {
      int days=HistDays();
      g_lastDone=(datetime)((long)cur-(long)days*86400);
      MqlRates r[];
      ArraySetAsSeries(r,false);
      int n=CopyRates(_Symbol,g_tf,(datetime)((long)g_lastDone+1),(datetime)((long)cur-1),r);
      while(n<=0 && days>20)                                      // chưa tải đủ hoặc xin quá giới hạn: lùi dần
        {
         days=days*2/3;
         g_lastDone=(datetime)((long)cur-(long)days*86400);
         n=CopyRates(_Symbol,g_tf,(datetime)((long)g_lastDone+1),(datetime)((long)cur-1),r);
        }
      g_live=false;
      RestoreShadows();
      for(int i=0;i<n;i++) { g_lastDone=r[i].time; FeedBar(r[i]); }
      // setup đã sẵn sàng trong lúc EA chưa chạy thì coi như lỡ, không đuổi giá
      for(int i=0;i<g_nSet;i++)
         if(g_set[i].state==ST_READY && g_set[i].barsReady>1) g_set[i].state=ST_DONE;
      CompactSetups();
      if(g_pair==PAIR_ASIA) AsiaCheckNow(cur);
      g_lastBar=cur;
     }
   if(InpExit!=EXIT_METHOD && IsDayPair())
     {
      Print("Ban do thanh khoan: ",IntegerToString(g_lqNd)," phien, ",IntegerToString(g_lqNh)," nen H1");
      if(g_lqNd<20 && !(bool)MQLInfoInteger(MQL_TESTER)) Print("CANH BAO: moi co ",IntegerToString(g_lqNd)," phien lich su. Mo bieu do, keo ve truoc cho MT5 tai them (hoac tang Max bars in chart), roi gan lai bot.");
     }
   // lệnh chờ cũ không còn setup đi kèm nên xóa cho an toàn
   for(int i=OrdersTotal()-1;i>=0;i--)
     {
      ulong tk=OrderGetTicket(i);
      if(tk==0) continue;
      if(OrderGetString(ORDER_SYMBOL)==_Symbol && OrderGetInteger(ORDER_MAGIC)==g_magic) g_trade.OrderDelete(tk);
     }
   AdoptPosition();
   if(g_pair==PAIR_NOISE) NoiseRecheck();
   DailyReset();
   RestoreDay();
   Print("TTFM MemoryBot san sang. Gio server ",TStr(TimeCurrent())," = New York ",TStr(ToNY(TimeCurrent())),". Neu sai gio New York, chinh InpServerTZ.");
   UpdatePanel();
   return(INIT_SUCCEEDED);
  }

// Khởi động lại giữa chừng: nhận lại vị thế đang mở để vẫn có phần kiểm tra lại
void AdoptPosition()
  {
   ulong id=FindPosition(0);
   if(id==0) return;
   SSetup s;
   ResetSetup(s);
   s.id=_Symbol+"-NHANLAI-"+IntegerToString((long)id);
   s.dir=(PositionGetInteger(POSITION_TYPE)==POSITION_TYPE_BUY?1:-1);
   s.type=2; s.state=ST_OPEN; s.posId=id; s.decided=true;
   s.entry=PositionGetDouble(POSITION_PRICE_OPEN);
   s.sl=PositionGetDouble(POSITION_SL);
   if(s.sl>0 && s.dir*(s.sl-s.entry)>=0) s.beDone=true;             // SL đã được dời trước khi khởi động lại
   s.tp=PositionGetDouble(POSITION_TP);
   s.lot=PositionGetDouble(POSITION_VOLUME);
   s.risk=MathAbs(s.entry-s.sl);
   double tv=SymbolInfoDouble(_Symbol,SYMBOL_TRADE_TICK_VALUE);
   double ts=SymbolInfoDouble(_Symbol,SYMBOL_TRADE_TICK_SIZE);
   if(ts>0) s.riskMoney=s.lot*s.risk/ts*tv;
   s.tOpen=(datetime)PositionGetInteger(POSITION_TIME);
   s.session=SessionName(ToNY(s.tOpen));
   s.bias=g_biasNow; s.biasRule=g_biasRule; s.swing=s.sl; s.htfName="không rõ (EA khởi động lại)";
   // tìm lại bản phân tích gốc của vị thế này trong nhật ký
   for(int i=g_nOpenRow-1;i>=0;i--)
     {
      string p[];
      int k=StringSplit(g_openRow[i],';',p);
      if(k<26 || StringToInteger(p[24])!=(long)id) continue;
      s.id=p[1];
      s.type=(int)StringToInteger(p[25]);
      s.bias=(int)StringToInteger(p[7]);
      s.biasRule="đọc lại từ nhật ký";
      s.score=(int)StringToInteger(p[8]);
      s.htfLevel=(p[9]=="1");
      s.cisdInC2=(p[10]=="1");
      s.fvg=(p[11]=="1");
      s.discount=(p[12]=="1");
      s.c1h=StringToDouble(p[13]); s.c1l=StringToDouble(p[14]); s.c2o=StringToDouble(p[15]);
      s.c2h=StringToDouble(p[16]); s.c2l=StringToDouble(p[17]);
      s.nyCreated=StringToTime(p[4]);
      string q[];
      if(s.type==11 || s.type==13)
        {
         int nq=StringSplit(p[2],'|',q);
         if(nq>=4) s.session=q[2];
         if(nq>=5) s.ctx=q[4];
        }
      s.c2c=StringToDouble(p[18]);
      s.cisd=StringToDouble(p[19]);
      s.sl=StringToDouble(p[21]);
      s.risk=MathAbs(s.entry-s.sl);
      if(ts>0) s.riskMoney=s.lot*s.risk/ts*tv;
      double lot0=StringToDouble(p[23]);
      if(k>27 && StringToDouble(p[27])>0) s.riskMoney=StringToDouble(p[27])*(lot0>0?s.lot/lot0:1.0);   // đúng số đã ghi lúc vào lệnh
      LeanRead(s,p);
      break;
     }
   ArrayResize(g_set,g_nSet+1,64);
   g_set[g_nSet]=s;
   g_nSet++;
   Print("Nhan lai vi the dang mo ",IntegerToString((long)id));
  }

void OnTick()
  {
   DailyReset();
   ManageOpen();
   CheckTotalDD();
   if(DailyLimitHit() && CountOpen()>0) { CloseAll("lỗ ngày"); ManageOpen(); }
   if(IsFridayStop(ToNY(TimeCurrent())) && CountOpen()>0) { CloseAll("cuối tuần"); ManageOpen(); }
   if(IsDayExit(ToNY(TimeCurrent())) && CountOpen()>0) { CloseAll("cuối phiên"); ManageOpen(); }
   if(InpSessionExit && IsDayPair() && g_pair!=PAIR_FIX && CountOpen()>0)
     {
      int left=SessionLeft();
      if(left>=0 && left<=300) { CloseAll("sàn đóng cửa sớm"); ManageOpen(); }
     }
   if(OldSession() && CountOpen()>0) { CloseAll("sang phiên mới"); ManageOpen(); }
   datetime cur=iTime(_Symbol,g_tf,0);
   if(cur<=0) return;
   if(cur!=g_lastBar)
     {
      g_lastBar=cur;
      PullBars((datetime)((long)cur-1));
      UpdatePanel();
     }
   if(g_pair==PAIR_ASIA) AsiaTick();     // cú phá được bắt theo từng tick, không đợi nến đóng
   if(g_pair==PAIR_FIX)  FixTick();
   if(g_pair==PAIR_SMC)  SmcTick();
  }

void OnDeinit(const int reason)
  {
   Comment("");
   ObjectsDeleteAll(0,"TTFM_");
   if((bool)MQLInfoInteger(MQL_TESTER) && !(bool)MQLInfoInteger(MQL_OPTIMIZATION)) WriteSummary();
  }

// Bảng tổng kết bộ nhớ theo từng nhóm setup
void WriteSummary()
  {
   string t="\r\n######## TỔNG KẾT BỘ NHỚ ########\r\n";
   string done[];
   int nd=0;
   for(int i=0;i<g_nMem;i++)
     {
      string s=g_mem[i].sig;
      bool seen=false;
      for(int k=0;k<nd;k++) if(done[k]==s) { seen=true; break; }
      if(seen) continue;
      ArrayResize(done,nd+1,64);
      done[nd]=s; nd++;
      int n,w;
      double avg;
      string last;
      MemStats(s,n,w,avg,last);
      t+=s+": "+IntegerToString(n)+" lần, thắng "+DoubleToString(100.0*w/n,0)+"%, trung bình "+DoubleToString(avg,2)+"R\r\n";
     }
   for(int c=1;c<=2;c++)
     {
      int n,w;
      double r;
      LeanStats(c,n,w,r);
      if(n>0) t+="LỆNH THẬT MANG NHÃN "+LeanName(c)+": "+IntegerToString(n)+" lệnh, thắng "+DoubleToString(100.0*w/n,0)+"%, trung bình "+DoubleToString(r/n,2)+"R, tổng "+DoubleToString(r,1)+"R\r\n";
     }
   AppendFile(g_fileTxt,t);
  }
//+------------------------------------------------------------------+

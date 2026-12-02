# استاندارد اتصال کارگزاری‌ها به Trading Bot

نسخهٔ بررسی: 2026-12-02 — مبنا: شاخهٔ `master` در commit `13d9b9ba1c870e09f09308289b228d3917144f90`.

این سند الگوی معماری اتصال کارگزاری، آماده‌سازی/ارسال تکی و صفی، شواهد لازم برای کارگزاری تازه و وضعیت فعلی آگاه و مفید را تعریف می‌کند. این سند قرارداد رسمی API هیچ کارگزاری نیست. هرجا شاهد کد یا Network نداریم، مورد «نامشخص» می‌ماند و نباید حدس زده شود.

## 1. تصمیم معماری

```text
UI / Trigger
  → OrderQueue (هر ورودی با account_id و broker_name صریح)
  → adapter صف و ExecutionPlanner (یک مقصد در هر plan)
  → DispatchIntegration / DispatchCore
  → BrokerManager: broker و InstrumentProvider همان حساب
  → OrderEngine: M6-A تا M6-E
  → Broker interface
  → پیاده‌سازی اختصاصی کارگزاری
  → API کارگزاری
```

تنها نقطهٔ ساخت payload، احراز هویت، تبدیل شناسهٔ نماد و ارتباط شبکه adapter کارگزاری است. Core/UI نباید URL، header، token، enum یا JSON اختصاصی کارگزاری را بسازند. مسیر موجود باید حفظ شود؛ ساخت مسیر موازی از UI یا فراخوانی مستقیم API ممنوع است.

## 2. قرارداد مشترک کارگزاری

پیاده‌سازی جدید زیر `brokers/<broker>/` قرار می‌گیرد و قراردادهای `brokers/base.py` را رعایت می‌کند:

- `Broker`: `name`, `login`, `get_account`, `place_order(order, live=False)`, `cancel_order`, `get_trading_state`, `get_buy_capacity`, `get_sell_capacity`.
- `InstrumentProvider`: نگاشت کد نماد داخلی (`ins_code`) به زوج `Instrument` و `BrokerInstrument`؛ عدم قطعیت باید با `InstrumentLookupError` اعلام شود. شناسه‌ها هرگز با شباهت نام جایگزین نمی‌شوند.
- قابلیت‌های تکمیلی مانند `get_tradable_balance` و `get_commission_info` فقط وقتی اضافه/override می‌شوند که منبع معتبر و قرارداد پاسخ مشخص باشد؛ عدم پشتیبانی باید نامشخص/خطای کنترل‌شده بماند، نه مقدار ساختگی.
- `BrokerManager` ثبت broker و provider را انجام می‌دهد؛ برای اجرای حساب‌محور از `get_for_account(account_id, broker_name)` و `get_instrument_provider_for_account(...)` استفاده می‌شود. هیچ fallback به broker سراسری یا حساب فعال دیگری مجاز نیست.
- هر زوج `(account_id, broker_name)` runtime، نشست HTTP، توکن‌ها، handler بازیابی احراز هویت و provider/cache مستقل دارد. اسرار فقط در vault امن می‌مانند؛ log و سند فقط دادهٔ پاک‌سازی‌شده دارند.

Adapter باید خطاها را به تفکیک رد قطعی، خطای پیش از ارسال، و نتیجهٔ نامعلوم پس از handoff گزارش کند. timeout بعد از شروع POST مبهم است: retry خودکار ممنوع. HTTP 200 به‌تنهایی موفقیت نیست؛ پاسخ business باید طبق schema اعتبارسنجی شود.

## 3. آماده‌سازی و گیت‌های پیش از ارسال

برای هر Order، OrderEngine و validator موجود مرجع‌اند. ترتیب مفهومی: تطبیق هویت نماد (M6-A)، دریافت وضعیت معامله از منبع معتبر و مجازبودن ثبت، اعتبارسنجی قیمت/تعداد/حساب (M6-B)، ظرفیت پولی و تعداد خرید (M6-C)، دارایی/تعداد قابل‌فروش (M6-D)، و مقایسهٔ نهایی تعداد با ظرفیت (M6-E). هر دادهٔ مفقود، stale، نامعتبر یا هر خطای منبع باید fail-closed شود.

قدرت خرید پولی حساب با ظرفیت تعداد نماد یکی نیست: ورودی پولی از snapshot معتبر همان حساب به `Account.tradable_balance_t1` می‌رسد؛ سپس adapter آن را همراه شناسهٔ نماد، سمت و قیمت به محاسبه/endpoint ظرفیت نماد می‌دهد. برای فروش، adapter باید دارایی قابل فروش همان نماد و همان حساب را برگرداند. Core فرمول یا endpoint اختصاصی را حدس نمی‌زند.

هر درخواست ظرفیت باید با همان حساب، instrument، سمت، قیمت و snapshot سفارش سازگار باشد. پاسخ عددی باید نوع/دامنه‌اش بررسی شود (bool عدد محسوب نشود، منفی/ناقص رد شود). هیچ adapter مجاز نیست وضعیت نماد یا ظرفیت را با مقدار default خوش‌بینانه جایگزین کند.

## 4. ارسال تکی و دسته‌ای/رگباری

### ارسال تکی

«ارسال یکبار سفارشات» برای صف یک‌عضوی همان مسیر صف/plan/DispatchCore/OrderEngine را اجرا می‌کند. در Live دستی، پیاده‌سازی فعلی معماری یک‌بارمصرف دارد: batch تک‌حساب/تک‌کارگزاری freeze می‌شود، همهٔ سفارش‌ها پیشاپیش آماده و از M6 عبور می‌کنند، کاربر همان خلاصهٔ دقیق را تأیید می‌کند، snapshot حساب/نشست/صف دوباره تطبیق داده می‌شود و handoff فقط از متد broker-owned با permit محدود انجام می‌شود. ارسال مستقیم از UI یا فعال‌کردن قفل عمومی کارگزاری جایگزین مجاز نیست.

### صف چندسفارشی

هر QueueEntry مقصد صریح خودش را نگه می‌دارد. انتخاب چند سفارش برای یک plan تنها وقتی مجاز است که همه به همان `(account_id, broker_name)` bind شده باشند؛ mixed destination باید رد شود یا در orchestration بالادستی به گروه‌های مستقل با مجوز و نتیجه‌های جدا تقسیم شود. adapter صف موجود یک plan را برای یک مقصد می‌سازد و خودش dispatch موازی/گروه‌بندی نمی‌کند.

### رگباری/زمان‌بندی

رگباری یک پروتکل ارسال جدا نیست: trigger/scheduler فقط زمان و تعداد turnها را تعیین می‌کند؛ هر سفارش/turn همچنان از مسیر موجود و گیت‌هایش می‌گذرد. تنظیم cadence باید از UI بیاید؛ هر turn نباید برای پاسخ turn قبل منتظر بماند مگر سیاست محصول خلافش را صریحاً تعیین کرده باشد. Stop از turnهای آینده جلوگیری می‌کند اما handoffهای شروع‌شده را لغو نمی‌کند. هیچ retry برای timeout مبهم انجام نمی‌شود.

**محدودیت وضعیت فعلی:** مستندات فعلی می‌گویند Live دستی تک‌اجرا پیاده و offline-verified است، اما Live زمان‌بندی‌شده/رگباری partial و آمادهٔ production نیست. لاگ/تست fake یا موفقیت offline اثبات سفارش واقعی، پذیرش کارگزاری یا جایگاه در هستهٔ معاملات نیست.

## 5. قالب شواهد موردنیاز برای کارگزاری تازه

پیش از کدنویسی باید برای هر قابلیت یک ردیف شواهد با `منبع، تاریخ، محیط، method/path، schema پاک‌سازی‌شده، وضعیت مشاهده، سطح اطمینان و موارد نامعلوم` ثبت شود.

### هویت و نماد

1. شناسهٔ داخلی برنامه و شناسهٔ مقصد کارگزاری (ISIN/nscId/معادل)، نگاشت یکتا و روش اثبات تطبیق.
2. lookup جزئیات instrument و فیلدهای لازم برای ساخت سفارش؛ نوع دارایی/بازارهایی که پشتیبانی می‌شوند.
3. حدود مجاز قیمت، tick size، حداقل/حداکثر تعداد، lot size و وضعیت «مجاز برای ثبت سفارش»؛ منبع و زمان تازگی هرکدام.

### حساب و ظرفیت

4. احراز هویت رسمی/مشاهده‌شده، چرخهٔ نشست، refresh/logout، وابستگی به دستگاه، و روش امن نگهداری credential/token. Token یا cookie واقعی ذخیره/گزارش نشود.
5. snapshot قدرت خرید حساب و روشن‌کردن واحد پول/زمان تازگی/ماندهٔ قابل معامله؛ منبع update لحظه‌ای اگر وجود دارد.
6. ظرفیت خرید نمادمحور، دارایی قابل‌فروش، مسدودی‌ها و محدودیت هر سمت؛ تفکیک از ماندهٔ حساب.
7. کمیسیون/مالیات/گردکردن بر اساس نوع ابزار و سمت، و فرمولی که payload `totalValue`/commission را می‌سازد.

### قرارداد سفارش و نتیجه

8. payload دقیقِ پاک‌سازی‌شده برای BUY و SELL و انواع سفارش/اعتبار؛ معنای enumها و فیلدهای اختیاری. نمونه باید از فرم رسمی یا مستند رسمی باشد؛ مقادیر شخصی حذف شوند.
9. response business موفق/رد، شناسهٔ پیگیری، خطاهای validation و تفاوت HTTP success با پذیرش business.
10. timeout بعد از POST، تکرارپذیری/idempotency، rate limit، batch semantics, partial success, edit/cancel؛ نامعلوم‌ها صریح بمانند و retry mutation انجام نشود.
11. اگر فقط پیام پاسخ اولیه لازم است، آن را «پاسخ اولیه» بنامید؛ آن را با پذیرش OMS/بورس یا fill یکی نگیرید.

### روش ایمن جمع‌آوری

- اول مستند رسمی و sandbox/API مجاز؛ سپس کد client عمومی؛ سپس فقط capture طبیعی و read-only مرورگرِ کاربر.
- برای mutation، از replay/cURL/ارسال آزمایشی به بازار واقعی استفاده نشود. qualification زنده فقط با مجوز روشن، مقدار ناچیز انتخاب‌شده توسط مالک، خلاصهٔ دقیق و کنترل انسانی جداگانه است؛ agent سفارش واقعی نمی‌فرستد.
- هر شاهد در اسناد broker نگهداری شود، secrets و شناسه/مقادیر شخصی حذف شوند، و اختلاف میان مستند/کد/Network ثبت شود.

## 6. روش استاندارد اضافه‌کردن adapter

1. capability matrix و evidence ledger بالا را تکمیل و موارد unknown را فهرست کنید.
2. DTO/domain mapping را بدون تغییر Core تعریف کنید؛ شناسه و واحدها را با validation صریح map کنید.
3. auth/session و API client را داخل adapter، با runtime حساب‌محور و transport قابل تزریق برای آزمون بسازید.
4. `InstrumentProvider` اختصاصی را کنار adapter بسازید و resolve مبهم را fail-closed کنید.
5. متدهای Broker و capacity/trading-state را پیاده کنید؛ ابتدا read-only و سپس dry-run fake.
6. payload سفارش و parser پاسخ را فقط از قرارداد شاهددار پیاده کنید؛ ثبت قطعی/رد/نامعلوم را تفکیک و retry POST را حذف کنید.
7. قابلیت‌های Manual Live/Prepared/Scheduled را جدا و opt-in پیاده کنید؛ هیچ capability از وجود `place_order` استنتاج نشود. broker lock و SafetyGate مستقل بمانند.
8. با fake transport تست کنید: شناسهٔ اشتباه، نشست غایب/منقضی، خطای ظرفیت، رد business، timeout مبهم، دو حساب هم‌کارگزاری، دو کارگزاری، عدم retry، payload ثابت، و صف mixed.
9. focused و regression تست‌ها را اجرا کنید؛ سپس review مستقل diff، اسناد و نتیجه‌ها. qualification واقعی مرحله‌ای جداست.

## 7. جدول وضعیت فعلی شواهد

| قابلیت | آگاه | مفید / EasyTrader |
|---|---|---|
| adapter و provider در برنامه | Broker/Provider پیاده و در `BrokerManager` ثبت؛ حساب‌محور نیز موجود | پوشهٔ `brokers/mofid` فعلاً auth adapter و instrument provider دارد؛ `Broker` سفارش‌گذار و ثبت کامل در Manager در این baseline دیده نشد |
| قدرت خرید حساب | مسیر کارگزاری/حساب در پیاده‌سازی خود آگاه؛ جزئیات این سند محدود به کد موجود | `GET /easy/api/money` با `buyPowerT0/T1/T2` در Network سابقه دارد؛ dataflow اپ باید به account model درست bind شود |
| ظرفیت نماد BUY/SELL | متدهای capacity در adapter؛ BUY از `trades/calculatedquantity` و SELL از portfolio طبق کد | JavaScript منابع را از money، limits نماد و asset جدا می‌کند؛ جزئیات و اطمینان در مستندات مفید؛ قرارداد sell-capacity یکپارچهٔ مستقل هنوز قطعی نیست |
| وضعیت نماد | کد adapter از وضعیت TSETMC/`cEtaval` استفاده می‌کند و ناشناخته را رد می‌کند | وضعیت UI/نماد در اسناد JS بررسی شده؛ اتصال کامل آن به Broker trading-state و endpoint/statusهای لازم باید مشخص باشد |
| ثبت سفارش | payload و مسیرهای broker-owned در کد؛ Live دستی محدود پیاده، Live عمومی قفل است | `POST /core/api/v2/order` از JS و یک POST دستی در Network شناخته شده؛ نمونهٔ ثبت‌شده `isSuccessful:false` بوده، پس پذیرش موفق شاهد ندارد |
| رد/تأیید نهایی | پاسخ Broker در adapter؛ بازخورد جدا از ارسال است | schema و هم‌بستگی پاسخ اولیه با OMS/بورس در اسناد نامعلوم؛ طبق خواستهٔ محصول فعلاً feedback نهایی پیش‌نیاز ارسال نیست |
| ارسال batch/scheduled Live | Manual single-destination one-shot مستند؛ Scheduled Live partial/not production-ready | نه adapter ارسال مفید و نه توانایی رگباری مفید در کد این baseline مستند/تأیید نشده |

این جدول یک audit اولیهٔ کد/اسناد است، نه اعلام آمادگی معاملاتی.

## 8. معیار پذیرش برای اتصال تازه

اتصال فقط وقتی «کامل در سطح مشخص‌شده» خوانده می‌شود که: (الف) هر endpoint/field مصرف‌شده شاهد و schema داشته باشد؛ (ب) حساب و session تا انتهای مسیر bind بمانند؛ (پ) order تکی و صفی با identity ثابت از UI تا adapter برسند؛ (ت) همهٔ gateها پیش از هر POST اجرا شوند؛ (ث) response رد/موفق/نامعلوم درست تفکیک و timeout هرگز retry نشود؛ (ج) fake offline tests همهٔ موارد بالا را ثابت کنند؛ (چ) اسناد/roadmap وضعیت قابلیت را درست بگویند. Production readiness و پذیرش کارگزاری فقط با شواهد/مجوز مستقل اعلام می‌شوند.

## 9. منابع پروژه‌ای

- `AGENT_RULES.md`: جداسازی Core/adapter، عدم حدس API و محافظت از داده‌ها.
- `ARCHITECTURE.md`: زنجیرهٔ لایه‌ها و وضعیت متفاوت manual/scheduled Live.
- `DECISIONS.md`: هویت `(account_id, broker_name)`، runtime مستقل و fail-closed.
- `AI_HANDOFF.md`: Block 11 / manual one-shot و محدودیت‌های Live زمان‌بندی‌شده.
- `AI_PROJECT_MEMORY.md`, `PROJECT_CONTEXT.md`: هدف dispatch engine، حفظ M6 و نبود آمادگی production.
- `brokers/base.py`, `brokers/manager.py`, `core/order_queue.py`, `core/order_queue_adapter.py`, `core/dispatch_core.py`, `core/order_engine.py`, `core/live_order_authorization.py`.
- `brokers/agaah/broker.py`, `brokers/agaah/instrument_provider.py`, `brokers/agaah/auth_adapter.py`.
- `brokers/mofid/documentation/Documentation/README.md`, `integration-architecture.md`, `api-catalog.md`, `network-discovery.md`, `orders.md`, `account-and-balance.md`, `buying-selling-capacity.md`, `symbols-and-market.md`, `authentication.md`, `unknowns-and-risks.md`.

# نقشهٔ راه استخراج و تکمیل قراردادهای مفید

## هدف و روش استفاده

این سند مسیر مرحله‌ای تکمیل قراردادهای EasyTrader/Mofid را ثبت می‌کند تا هر مرحله با شواهد قبلی ادامه یابد و موارد حل‌شده دوباره از صفر بررسی نشوند. وضعیت‌ها بر اساس کد، مستندات و captureهای موجود در مخزن هستند. `Network-confirmed`، `JavaScript-only`، `پیاده‌سازی محلی` و `گزارش کاربر` شواهد متفاوت‌اند و جای یکدیگر را نمی‌گیرند.

در هر مرحله فقط قرارداد همان مرحله و شکاف‌هایش تکمیل شود. نتیجه باید شامل منبع شاهد، تاریخ/نسخه، محیط، method/path، schema پاک‌سازی‌شده، معنای فیلدها، موارد unknown، فایل‌های کد مرتبط و معیار بسته‌شدن باشد. هیچ credential، token، cookie، شناسهٔ واقعی حساب/سفارش یا مقدار مالی زنده در سند ثبت نشود. درخواست تغییردهنده را replay نکنید و سفارش واقعی برای استخراج قرارداد نفرستید.

## وضعیت خلاصهٔ ده قرارداد

| # | قرارداد لازم | آنچه اکنون داریم | وضعیت/آنچه برای بستن می‌خواهیم |
|---:|---|---|---|
| 1 | دامنه و انواع دارایی | دامنهٔ فعلی فقط سهام عادی است؛ هدف ارسال سرخطی از صف چندحسابی است. | صندوق، حق‌تقدم، آپشن، اوراق و دیگر ابزارها خارج از دامنه‌اند. سفارش جهت خودش را حفظ می‌کند و قراردادهای خارج از این دامنه تعمیم داده نمی‌شوند. |
| 2 | احراز هویت و نشست | ورود هر حساب مفید در برنامه انجام می‌شود و نشست همان حساب برای ارسال استفاده می‌شود. در صورت از دست رفتن نشست یا خطای احراز، کاربر دوباره وارد می‌شود. | برای scope فعلی به refresh خودکار تکیه نمی‌کنیم؛ پیش از ارسال، نبود نشست معتبر همان حساب باید ارسال همان حساب را متوقف و نیاز به ورود مجدد را اعلام کند. رفتار دقیق 401/403 در سرویس هنوز شاهد runtime ندارد و باید در پیاده‌سازی به خطای نیازمند ورود مجدد map شود؛ ارسال به حساب دیگر ممنوع است. |
| 3 | هویت، نگاشت و مشخصات نماد | Provider فقط‌خواندنی، نگاشت TSETMC به ISIN، تطبیق یکتا و call-siteهای کاتالوگ/marketdata/symbol-info در کد هستند؛ bundleهای محلی mapping وضعیت UI و mapper حدود را نشان می‌دهند. | **تحلیل شواهد محلی تکمیل شد؛ قرارداد preflight هنوز آماده نیست.** Network برای schema حدود/state capture قابل استناد ندارد؛ policy نهایی submit، type/unit برخی فیلدها و freshness هم تأیید نشده‌اند. تا تکمیل شاهد، state/limits حیاتیِ مفقود یا ناشناخته باید fail-closed شوند. جدول نتیجهٔ مرحلهٔ ۱ مرز هر شاهد را مشخص می‌کند. |
| 4 | قدرت خرید و دارایی حساب | پس از ورود هر حساب، قدرت خرید همان حساب از `/easy/api/money` خوانده و نمایش داده می‌شود. | بر اساس تصمیم محصول، این مقدار اطلاع‌رسانیِ وجه قابل معامله است؛ کاربر مسئول رعایت آن هنگام تعیین سفارش با احتساب کارمزد است. آن را به‌عنوان سقف تضمین‌شده یا قفل خودکار ارسال معرفی نکنیم. دارایی فروش خارج از دامنهٔ فعلی است. |
| 5 | حدود و ظرفیت نماد | JavaScript فرم برای BUY و SELL هرکدام جفت حداقل/حداکثر volume جدا دارد و آن‌ها را با affordability پولی خرید یا asset پرتفوی فروش ترکیب می‌کند. نمونه‌های حد دستی کاربر هم ثبت شده‌اند. order-entry فقط برای خلاصهٔ قدرت خرید نماد در JS دیده شده، نه منبع مستقیم range فرم. | منطق client-side تا حد خوبی مستند است؛ قرارداد داده و اتصال M6 مفید کامل نیست. Network/stream producer چهار volume limit و schema عدد/واحد را ثابت نمی‌کند؛ provider مقدارها را validate نمی‌کند؛ Broker مفید get_buy_capacity/get_sell_capacity در M6 ثبت/اثبات نشده. جزییات و fail-closed در نتیجهٔ مورد ۵ آمده است. |
| 6 | کمیسیون و محاسبه | bundleهای `main-JXOX7C46.js` و `chunk-CcbyFaDJ.js`، تجربه‌های پروژه در `دانش اتصال به مفید.md`، گزارش تصویر سهم در `MofidDoc.md` و payloadهای پاک‌سازی‌شدهٔ سهم/صندوق. | **تکمیل شد برای قرارداد محاسبات فرم عادی در دامنهٔ بررسی‌شده.** منبع نرخ، فرمول `totalValue`، تبدیل بودجه به تعداد، و fee نمایشی از هم تفکیک و ثبت شدند. اختلاف یک‌ریالی نمونهٔ تصویری سهم به‌عنوان اختلاف نمونه ثبت است؛ قرارداد سایر ابزارها و کسورات SELL خارج از شواهد این مرحله و deferred هستند. |
| 7 | payload ثبت سفارش | schema پاک‌سازی‌شدهٔ Network برای POST /core/api/v2/order، نمونهٔ کاربر از سفارش سهم، دانش اتصال به مفید و سازندهٔ فرم عادی در main-JXOX7C46.js. | تکمیل شد برای سفارش عادی سهام با اعتبار روزانه، BUY و SELL؛ صندوق و اعتبار غیروزانه خارج از دامنه‌اند. |
| 8 | پاسخ اولیه، خطا و ابهام ارسال | پاسخ موفق گزارش‌شده، رد تجاری Network با HTTP 200، و رفتار خطا/429 در JavaScript بررسی شدند. | تکمیل شد برای پاسخ اولیهٔ سفارش عادی سهام: success، رد business و transport مبهم تفکیک شده‌اند؛ timeout پس از شروع POST برابر UNKNOWN و بدون retry خودکار است. وضعیت نهایی OMS/بورس و fill خارج از دامنه‌اند. |
| 9 | صف چندحسابی و ارسال ترتیبی | در مرحلهٔ سرخطی، برای هر حساب حداکثر یک سفارش در هر نوبت اجرا می‌شود؛ مقصد حساب و کارگزاری صریح است. | سفارش‌ها به‌ترتیب و با درخواست تکی ارسال می‌شوند؛ تکرار یک حساب در یک plan رد می‌شود. batch مفید خارج از دامنه است؛ نتیجهٔ هر حساب جدا ثبت می‌شود. |
| 10 | اتصال مسیر صف به مفید | مسیر عمومی صف→Planner→DispatchCore→OrderEngine وجود دارد؛ `BrokerManager` فقط آگاه را ثبت می‌کند. مفید auth adapter و provider نماد فقط‌خواندنی دارد؛ Broker مفید و factory حساب‌محور آن در checkout فعلی مشاهده نشد. | **قرارداد اتصال و معیار پذیرش مستند شد؛ اجرای مفید از مسیر صف هنوز پیاده‌سازی/تأیید نشده است.** برای بستن باید Broker مستقل مفید، ثبت account-scoped، مسیر POST، گیت‌های عمومی و آزمون‌های fake/offline در یک تسک پیاده‌سازی جدا تکمیل شوند. |

## توالی اجرای مرحله‌ای

### وضعیت مرحلهٔ 0 — دامنهٔ شواهد (مورد 1)

**تصمیم دامنه:** مرحلهٔ فعلی فقط سهام عادی است و هدف آن ارسال سرخطی از صف چندحسابی است. صندوق طلا و سایر ابزارها خارج از دامنه‌اند. هر سفارش جهت خود را حفظ می‌کند؛ قرارداد BUY/SELL فقط در جایی قابل استفاده است که فیلدهای همان جهت شاهد داشته باشند.

**منابع:** جدول نمونه‌ها در `../../../../دانش اتصال به مفید.md`؛ بخش Network-observed و بخش Unresolved در `mofid-order-configuration-roadmap.md`؛ قراردادهای عمومی API در `orders.md`. نمونهٔ کاربر شاهد درخواست مشاهده‌شده است، نه سند رسمی مفید و نه اثبات پوشش همهٔ انواع سفارش.

**معیار بستن مورد 1:** انجام شد به‌عنوان تعیین دامنهٔ استخراج مبتنی بر شواهد. اگر scope محصول باید SELL یا ابزار دیگری را شامل کند، آن قابلیت به‌صورت مرحلهٔ جداگانه اضافه می‌شود و قراردادهایش مستقل استخراج می‌شوند.

### وضعیت مرحلهٔ 2 — احراز هویت و نشست (مورد 2)

**نتیجه:** قرارداد ورود اولیه و خواندن قدرت خرید برای حساب مفید به اندازهٔ کافی مستند و در نسخهٔ کاری به‌صورت دستی تأیید شده است. قرارداد نشست پایدار برای ارسال سفارش هنوز کامل نیست.

**آنچه بسته شد:**

- OIDC authorize/callback و token exchange با مسیرها و schema پاک‌سازی‌شده در `authentication.md` ثبت شده‌اند؛ Network status موفق برای مراحل مشاهده‌شده دارد و JavaScript پیاده‌سازی redirect را نشان می‌دهد.
- نشست برنامه: `POST /easy/api/account/same-login` با schema درخواست پاک‌سازی‌شده و `GET /easy/api/startsession` با پاسخ `{serverTime, startSessionTimeStamp}`؛ هر دو Network-observed. سپس `GET /easy/api/money` قدرت خرید را می‌دهد.
- خروج از رابط: `POST /easy/api/account/logout` و OIDC end-session در capture طبیعی مشاهده شده‌اند؛ پاسخ logout schema کامل ندارد.
- در نسخهٔ کاری ورود مفید و نمایش قدرت خرید دستی تأیید شده است؛ این شاهد ورود/read-only است، نه ارسال سفارش یا refresh.
- کد محلی `MofidAuthenticationAdapter` ورود PKCE، challenge/login، token exchange، نگهداری in-memory session و `get_tradable_balance()` را دارد. `AuthenticationService` adapterها را جداگانه به ازای account_id نگه می‌دارد؛ factory مفید در `ui/main_window.py` تزریق شده است. این شواهد دربارهٔ کد محلی‌اند و تضمین runtime در HEAD/محیط دیگر نیستند.

**موارد باز برای قابلیت ارسال:**

| زیرقرارداد | شاهد فعلی | وضعیت لازم برای بستن |
|---|---|---|
| اعتبار و انقضای token | پاسخ token نمونه `expires_in` دارد؛ refresh جدا در capture دیده نشده و تنظیم JavaScript `automaticSilentRenew:false` گزارش شده | روشن‌کردن اینکه adapter هنگام expiry چه می‌کند؛ expiry واقعی و refresh نباید حدس زده شوند |
| refresh | قرارداد عمومی `AuthenticationAdapter` متد `refresh_authenticated_session()` دارد؛ در `MofidAuthenticationAdapter` متد override/پیاده‌شده دیده نشد؛ schema پاسخ نمونه refresh_token نداشت | بررسی bundle و شواهد مجاز برای refresh grant؛ اگر مفید refresh قابل اتکا ندارد، ثبت سیاست انقضا/ورود مجدد و عدم ارسال با token منقضی |
| 401/403 | capture طبیعی status 401/403 نداشت؛ JavaScript شاخه‌های interceptor دارد؛ رفتار runtime روشن نیست | تعیین رفتار safe read و اطمینان از اینکه POST سفارش پس از 401 هرگز خودکار replay نمی‌شود |
| `same-login` و logout | درخواست‌ها Network-observed؛ response/body ناقص | response لازم/اثر واقعی را فقط اگر برای scope سفارش لازم است مستند کن؛ body/status را حدس نزن |
| جداسازی حساب | `AuthenticationService` نگهداری adapter به‌ازای account_id را پیاده می‌کند؛ adapter جدید session و UUID می‌سازد؛ wiring مفید در MainWindow هست | تکمیل بررسی/test آفلاین دو حساب مفید: token/session/adapter مستقل؛ logout/clear یک حساب روی دیگری اثر نگذارد |
| مجوز و وابستگی دستگاه | کد adapter به client_id, redirect_uri و build صریح نیاز دارد؛ مجوز رسمی machine-to-machine در اسناد تأیید نشده | تنظیمات لازم و مجازبودن روش اتصال را از قرارداد معتبر/سیاست کارگزاری روشن کن؛ secret یا مقدار خصوصی را وارد سند نکن |

**فایل‌های بررسی‌شده:** `brokers/mofid/auth_adapter.py`, `brokers/authentication.py`, `ui/authentication_service.py`, `ui/main_window.py`, `ui/session_manager.py`, `authentication.md`, `mofid-login-roadmap.md`.

**وضعیت مرحله:** ورود اولیه و snapshot قدرت خرید بسته‌اند؛ بند ۲ برای اتصال سفارش **نیمه‌بسته** است. مرحلهٔ ۳ می‌تواند روی قراردادهای read-only ثبت‌شده ادامه یابد، ولی هیچ پیاده‌سازی ارسال زنده نباید فرض کند refresh یا recovery آماده است. برای بستن نهایی مورد ۲، unknownهای بالا باید با evidence موجود/مجاز بسته شوند یا به محدودیت صریح fail-closed تبدیل شوند.

### مرحلهٔ 0 — baseline و دامنه

- **هدف:** commit/worktree مرجع را ثبت و انواع دارایی و قابلیت‌های داخل scope را مشخص کنیم.
- **مبنای موجود:** `AGENT_RULES.md`, `ARCHITECTURE.md`, `DECISIONS.md`, `AI_HANDOFF.md`, `AI_PROJECT_MEMORY.md`, `PROJECT_CONTEXT.md` و این پوشه.
- **خروجی:** scope matrix با Included/Deferred، commit، منابع موجود و فهرست مراحل.
- **بستن مرحله:** روشن باشد که تحویل فعلی فقط استخراج قرارداد است یا شامل پیاده‌سازی هم هست؛ هیچ claim زنده‌ای از baseline قدیمی به نسخهٔ فعلی منتقل نشود.

### مرحلهٔ 1 — هویت نماد و قراردادهای فقط‌خواندنی

- **شامل:** مورد 3 و شکاف‌های باقیماندهٔ مورد 5؛ TSETMC→ISIN، catalogue، marketdata، symbol-info، state و volume limits.
- **منابع:** `mofid-order-configuration-roadmap.md`, `symbols-and-market.md`, `buying-selling-capacity.md`, `network-discovery.md`, `brokers/mofid/instrument_provider.py` و JS محلی.
- **خروجی:** جدول فیلد→endpoint/stream→mapper→مصرف‌کننده، freshness، type/unit و unknown.
- **عدم انجام:** submit سفارش یا replay mutation.

#### نتیجهٔ مورد ۳ — هویت، نگاشت و مشخصات نماد (BUY سهام عادی)

| داده/فیلد | منبع و وضعیت شاهد | نگاشت در نسخهٔ کاری | نتیجه/شکاف باقی‌مانده |
|---|---|---|---|
| TSETMC ins_code → ISIN مفید | TSETMC GetInstrumentInfo/{insCode} در mofid-order-configuration-roadmap.md ثبت شده؛ این شناسه از ISIN شرکت cIsin جداست | TSETMC.get_info(ins_code)؛ instrument_id به‌عنوان ISIN می‌خواند و ins_code برگشتی را با ورودی تطبیق می‌دهد | پیاده‌سازی پایه موجود؛ روی mismatch یا نبود شناسه fail-closed. نمونهٔ تطبیق به‌تنهایی همهٔ نمادها را اثبات نمی‌کند. |
| کاتالوگ و مشخصات پایه | POST /symbols/api/symbols/all با {hash:"null"} در JS ثبت شده؛ symbols-and-market.md برای آن source/offset می‌دهد | provider ردیف یکتای symbolIsin را لازم می‌داند؛ symbolName, buyCommission, hidePrice, csize, minDealableCount را می‌خواند | uniqueness check هست. نوع/واحد و semantics همهٔ فیلدها باید از bundle/capture مستقل تثبیت شوند؛ minDealableCount مساوی lot size بودن ثابت نشده. |
| marketdata و حدود نماد | call-site REST در JS ثابت است، اما network-discovery.md و symbols-and-market.md می‌گویند capture موجود حدود را ندارد؛ سند قدیمی‌تر ادعای قوی‌تر Network-observed دارد که با جزئیات capture پشتیبانی نمی‌شود. | provider این endpoint را می‌خواند و map می‌کند؛ چهار valid-volume limit در mapper جریان symbol نیز دیده می‌شوند، اما اتصالشان به REST response اثبات نشده است. | schema کامل limits/state را Network-confirmed نمی‌نامیم. provider حاضر نباید fallback حدسی را مجاز تلقی کند؛ جزئیات و fail-closed در جدول مرحله آمده است. |
| symbol-info-data | POST /symbols/api/MarketData/symbol-info-data با {isin} و فیلدهای عمومی در mofid-order-configuration-roadmap.md گزارش شده؛ symbols-and-market.md همان call-site را JS-observed و پاسخ را opaque می‌داند | provider آن را می‌خواند، ISIN پاسخ را در صورت وجود بررسی می‌کند؛ price bounds را fallback می‌گیرد | استفادهٔ محلی ثابت است؛ schema/لزوم فیلدها و اینکه fallbackها واقعاً از runtime می‌آیند، با capture سازگار و شاهددار تثبیت نشده است. |
| state نماد و مجازبودن | JavaScript-only، صریح: chunk-CcbyFaDJ.js تابع Sz کدها را به رنگ و FTe به عنوان تبدیل می‌کند؛ chunk-D2zNS8n1.js عنوان/رنگ را در symbol-state-icon نشان می‌دهد. | A/65=مجاز (سبز)؛ AS=مجاز-متوقف (زرد)؛ AR=مجاز-محفوظ (زرد)؛ AG=مجاز-مسدود (قرمز)؛ I/73=ممنوع (قرمز)؛ IG=ممنوع-مسدود، IS=ممنوع-متوقف و IR=ممنوع-محفوظ (قرمز). کد ناشناخته عنوان ندارد و رنگ خالی است. | معنای برچسب UI روشن شد؛ policy واقعی submit جداست. chunk-BO8VqOCp.js زمان مجاز ثبت را جداگانه با stateهای زمانی preTrading/trading/tal بررسی می‌کند. پس state سبز به‌تنهایی مجوز ثبت نیست؛ برای adapter، state گمشده/ناشناخته باید رد شود تا قاعدهٔ submit مستقل تأیید شود. |
| validation و freshness | provider برای buyCommission و buyRatio فقط Decimal متناهی/نامنفی را validate می‌کند؛ cache بر اساس ins_code است و refresh_cache() کل cache را پاک می‌کند. interface و callerهای provider نیز refresh صریح دارند. | سایر price/quantity/tick/state fields مستقیم به BrokerInstrument می‌روند؛ TTL/timestamp در provider نیست. | معلوم شد cache تا refresh صریح نگه‌داری می‌شود؛ اما مدت اعتبار قراردادی ندارد. حدود عددی، integer بودن حجم، ترتیب low/high، tick سازگار و اعتبار زمانی validate/تعریف نشده‌اند. |

#### رفع تناقض منابع و تفکیک فیلدها

- سطح Network: مستندات با هم ناسازگارند. network-discovery.md در بخش «حدود MarketData» و جدول «ارزیابی Network برای این نشست»، همراه symbols-and-market.md، صریحاً می‌گویند POST marketdata/v2 در capture موجود نیست و schema حدود حجم از Network نداریم. بنابراین این ثبت جزئیات‌شده را مبنا می‌گیریم؛ ادعای Network-observed در mofid-order-configuration-roadmap.md برای schema کامل بازار، تا ارائهٔ capture قابل ارجاع، بیش از شواهد در دسترس است و باید فقط گزارش قبلی تلقی شود. symbol-info-data در JS call-site دارد، ولی schema کامل پاسخ در یادداشت Network موجود نیست.
- حدود تعداد: chunk-miVgflIQ.js mapper دادهٔ نماد، کلیدهای min-valid-buy-volume, max-valid-buy-volume, min-valid-sell-volume, max-valid-sell-volume را به propertyهای عددی تبدیل می‌کند. فرم بر اساس سمت، pair خرید یا فروش را مصرف می‌کند. همین سند می‌گوید REST GetMarketData فقط bestBuyQuantity, bestSellQuantity, lowPrice, highPrice را map می‌کند؛ پس منبع runtime آن چهار حد، REST یا stream، هنوز معلوم نیست.
- قیمت و tick: REST lowPrice/highPrice در مدل ساده به کمینه/بیشینه قیمت روزانه map می‌شوند؛ آن‌ها را با highAllowedPrice/lowAllowedPrice یا tick یکی نگیریم. در mapper stream، min-dealable-price به priceTickSize می‌رود؛ mapping کد روشن است، اما نام/معنای قراردادی و واحد tick برای هر نماد مستقل تأیید نشده.
- حداقل قابل معامله و lot: محاسبه‌گر از minDealableCount در منطق حداقل/گردکردن سفارش استفاده می‌کند، اما این نام به‌تنهایی اثبات نمی‌کند lot size عمومی همهٔ سهام است. provider فعلی آن را هم به minimum_order_quantity و هم به lot_size می‌گذارد؛ این فرض محلیِ تأییدنشده نباید مبنای قرارداد عمومی شود.
- قیمت‌گذاری پایه: /symbols/api/symbols/all در JS call-site دارد و provider buyCommission, hidePrice, csize, minDealableCount را از ردیف کاتالوگ می‌خواند؛ برای همهٔ این فیلدها type/unit/capture قابل ارجاع در اسناد Network حاضر ثبت نشده است.
- نسخه/دامنه: بررسی روی bundleهای محلی chunk-CcbyFaDJ.js, chunk-D2zNS8n1.js, chunk-BO8VqOCp.js, chunk-miVgflIQ.js, main-JXOX7C46.js انجام شد. build ID یا تاریخ deploy قابل استناد از همین اسناد تثبیت نشد؛ نتیجه فقط به همین فایل‌های حاضر و BUY سهام عادی محدود است.

**نتیجهٔ مرحله:** ابهام‌های قابل حل از شواهد محلی—نگاشت کد state به عنوان/رنگ، تفاوت mapper REST و stream، نگاشت min-dealable-price و رفتار cache—شفاف و شاهددار شدند. مورد ۳ برای **هویت و شرح JavaScript محلی** بسته شد؛ اما قرارداد نماد **برای preflight/ارسال کامل نیست**: schema زمان اجرا برای limits/state، policy واقعی submit، type/unit فیلدهای حیاتی، freshness و build ID مدرک کافی ندارند. هرکدام جداگانه نام‌گذاری و تصمیم امن تا زمان دریافت شاهد مشخص شده است؛ مورد نامعلوم به حدس تبدیل نشده است.

**شاهد لازم برای حذف unknownهای باقی‌مانده:** (۱) capture پاک‌سازی‌شدهٔ طبیعی Fetch/XHR یا stream که presence/type فیلدهای state و limits نماد را نشان دهد؛ (۲) dataflow bundle تا شرط نهایی submit برای تعیین اینکه کدام stateها فقط label هستند و کدام ثبت را مجاز می‌کنند؛ (۳) نمونه/schema معتبر برای type و unit minDealableCount, min/max volume و min-dealable-price؛ (۴) timestamp یا قاعدهٔ قراردادی freshness و build/deploy قابل انتساب. بدون این شواهد، تصمیم امن این است که روی دادهٔ لازمِ مفقود/ناشناخته ارسال متوقف شود؛ هیچ mutation یا سفارش برای استخراج لازم نیست.

### مرحلهٔ 2 — نشست و snapshot حساب

- **شامل:** مورد 2 و snapshotهای مورد 4؛ OIDC/session، `buyPowerT2`, portfolio asset، account ownership و تازگی.
- **منابع:** `authentication.md`, `account-and-balance.md`, `network-discovery.md`, `brokers/mofid/auth_adapter.py` و composition حساب برنامه.
- **خروجی:** state diagram ورود تا runtime معتبر/نامعتبر، schema پاک‌سازی‌شده و قرارداد دسترسی account-scoped.
- **وضعیت فعلی:** ورود اولیه، callback/token exchange در شواهد، شروع نشست، same-login، logout و خواندن قدرت خرید ثبت شده‌اند؛ ورود و نمایش قدرت خرید در نسخهٔ کاری دستی تأیید شده‌اند. Refresh/expiry واقعی و 401/403 مشاهده نشده‌اند. Adapter فعلی مسیر ورود و balance را پیاده می‌کند، اما refresh authenticated session در آن پیاده نشده است.
- **کارهای همین مرحله:** (الف) مقایسهٔ `MofidAuthenticationAdapter` با `AuthenticationAdapter` و نحوهٔ تزریق آن در `AuthenticationService`؛ (ب) مشخص‌کردن اینکه UUID/device identity از کجا برای هر account می‌آید و آیا runtimeها جدا هستند؛ (پ) ثبت دقیق حد دانسته‌ها دربارهٔ refresh، expiry، 401/403 و logout؛ (ت) روشن‌کردن مجازبودن/شرط استفادهٔ مستقیم از endpointها، بدون ذخیرهٔ credential یا token.
- **فایل‌های مرجع:** `brokers/mofid/auth_adapter.py`, `brokers/authentication.py`, `ui/authentication_service.py`, `ui/session_manager.py`, `brokers/manager.py`, `authentication.md`, `mofid-login-roadmap.md`.
- **بستن مرحله:** flow ورود و identity حساب برای همان account قابل ردیابی باشد و معلوم شود سفارش فقط با runtime account-owned معتبر مجاز است. رفتار refresh/401 یا با شواهد مستقل بسته شود یا صریحاً قابلیت سفارش را تا refresh معتبر/ورود مجدد محدود کند؛ unknown به رفتار حدسی تبدیل نشود.

### نتیجهٔ مورد ۴ — قدرت خرید و دارایی حساب


#### قرارداد داده و زنجیرهٔ مصرف

| داده | منبع/شاهد | زنجیرهٔ مصرف فعلی | مرز و نتیجه |
|---|---|---|---|
| پول قابل خرید حساب | Network capture: GET /easy/api/money، HTTP 200؛ buyPowerT2:number در account-and-balance.md و network-discovery.md. JavaScript startup REST snapshot می‌گیرد و جداگانه Lightstreamer topic money را subscribe می‌کند. | MofidAuthenticationAdapter.get_tradable_balance() پس از احراز، POST /easy/api/account/same-login، GET /easy/api/startsession، سپس GET /easy/api/money می‌زند؛ buyPowerT2 را به‌صورت عدد صحیح نامنفی می‌پذیرد. AuthenticationService adapter/session همان account_id را مقید می‌کند. | snapshot و binding حساب در کد مشخص است. Lightstreamer فقط JavaScript mapping دارد و payload آن Network-confirmed نیست؛ snapshot live streaming تضمین نمی‌شود. buyPowerT0/T1، کیف پول/بانک و order-entry جایگزین buyPowerT2 نیستند. |
| cache و تازگی پول | AuthenticationService.PURCHASE_POWER_CACHE_TTL_SECONDS=30؛ رکورد cache به account، broker، adapter object و session token مقید است. stale cache جدا فقط آخرین snapshot موفق همان نشست را نگه می‌دارد و مسیرهای logout/relogin/failure/identity change آن را پاک می‌کنند. | فرم ابتدا cache معتبر می‌خواند؛ اگر منقضی/غایب باشد get_tradable_balance(account_id) را صدا می‌زند. در برخی مسیرهای preview مقدار stale ممکن است fallback محاسباتی باشد. | ۳۰ ثانیه policy داخلی برنامه است، نه تضمین مفید. مقدار stale مجوز ارسال نیست. preflight باید fetch موفق یا snapshot تازهٔ همان account/session را بخواهد؛ failure/expired data نباید خرید را مجاز کند. |
| دارایی قابل فروش | Network capture: GET /assetmodule/api/performance، HTTP 200؛ items[] شامل symbolIsin:string و asset:number در schema پاک‌سازی‌شده. JavaScript response را در portfolio store می‌گذارد و consumer برای همان symbolIsin asset را می‌گیرد. | فرم فروش max quantity را از دارایی portfolio همان نماد می‌سازد. این مقدار با cash power حساب و limits تعداد نماد متفاوت است. | snapshot و mapping معلوم‌اند؛ Network در capture حاضر تازگی/stream update دارایی را ثابت نمی‌کند. ردیف مفقود، مبهم، منفی/ناصحیح یا قدیمی نباید با حدس یا cached UI count مجاز شود. |
| ظرفیت تعداد نماد | JavaScript form: buy limits از minValidBuyVolume/maxValidBuyVolume؛ sell limits از minValidSellVolume/maxValidSellVolume. منبع Network این limits در capture حاضر نامشخص است (مورد ۳). | با قیمت/محاسبه‌گر و سمت سفارش روی quantity اعمال می‌شود؛ buyPower پول و portfolio asset دارایی‌اند. | سه سقف جدا هستند: پول حساب برای affordability خرید، asset برای دارایی فروش، valid volume برای حد تعداد همان نماد. همه باید هم‌زمان برقرار باشند. |

#### ردیابی قطعی تا ارسال یک‌باره و نقص فعلی

ردیابی کد موجود (ui/order_configuration_page.py → ui/live_order_gate.py → core/order_engine.py):

1. فرم/ماشین‌حساب قدرت خرید را برای نمایش و محاسبه می‌خواند. در مسیرهای محاسبه امکان استفاده از cache یا مقدار stale وجود دارد؛ این مسیر به‌تنهایی مجوز Live نیست.
2. پس از درخواست ارسال یک‌باره، check_manual_live_preflight() در ui/live_order_gate.py authentication_service.get_purchase_power(account_id) را می‌خواند. این API در صورت cache معتبر ممکن است snapshot تا ۳۰ ثانیه‌ای بدهد؛ «خواندن از همان حساب» ثابت است، اما این call الزاماً fetch تازه از شبکه نیست. متغیر/پیام آن در کد با برچسب T1 نام‌گذاری شده، درحالی‌که adapter مفید مقدار buyPowerT2 را می‌دهد؛ نام داخلی T1 قرارداد wire مفید نیست.
3. گیت فعلی مبلغ لازم را برای سفارش‌های BUY با جمع price × quantity محاسبه و با balance مقایسه می‌کند؛ در این جمع کمیسیون نیست. چند سفارش را با مجموع اسمی مقایسه می‌کند. بنابراین گیت preflight موجود برای مفید کافی نیست: affordability پس از commission اثبات نشده است. سفارش‌ها برای مفید نیز نباید فرضاً با ظرفیت M6 آگاه اعتبارسنجی شوند.
4. همان balance روی یک کپی موقت Account.tradable_balance_t1 گذاشته و prepared M6 را validate می‌کند. OrderEngine سپس broker.get_buy_capacity(...) را برای M6-C می‌خواهد. کد موجود MofidAuthenticationAdapter فقط adapter احراز/خواندن حساب و نماد است و Broker سفارش‌گذار/ظرفیت‌محور مفید یا registration account-scoped آن در مسیر توصیف‌شده دیده نشده است؛ پس گذر موفق M6 برای یک Broker مفید فعلاً اثبات نشده است.
5. اگر preflight موفق شود، permit به یک batch و queue fingerprint مقید می‌شود و UI قبل از ارسال دوباره نشست و snapshot صف را چک می‌کند. این کنترل‌های هویت/تمامیت مفیدند، ولی کمبود محاسبه commission را جبران نمی‌کنند.

**نتیجهٔ فنی:** نقطهٔ تاریک عملیاتی حل شد؛ پاسخ دقیق این است که fresh-account read در preflight وجود دارد، اما stale-cache تا TTL می‌تواند پاسخ دهد، هزینهٔ مورد مقایسه commission را کم دارد، و M6 ظرفیت Broker مفید را ثابت نمی‌کند. بنابراین مورد ۴ از نظر منبع و wiring حساب فهمیده شد، ولی خرید Live مفید تا اصلاح محاسبهٔ تمام‌هزینه و adapter-scoped M6 ایمن/تکمیل‌شده محسوب نمی‌شود. این مورد فقط مستند شد؛ در این مرحله کد ارسال تغییر نکرد.

#### قاعدهٔ affordability قابل استناد و شرط بستن

- خرید: تعداد در سقف مجاز نماد می‌ماند و هزینهٔ کل سفارش با buyPowerT2 همان حساب مقایسه می‌شود. قاعدهٔ لازم هزینهٔ نهایی با commission است؛ اما کد فعلی check_manual_live_preflight() فقط جمع price × quantity را می‌سنجد و commission را لحاظ نمی‌کند. این یک نقص اثبات‌شده است، نه unknown. فرمول/rounding دقیق برای ساخت total به مورد ۶ ارجاع می‌شود و پیش از اصلاح آن، Live BUY مفید نباید آماده اعلام شود.
- فروش: quantity نباید از دارایی قابل‌فروش همان ISIN در پرتفوی بیشتر شود و باید از valid-volume constraints نماد هم عبور کند. موجودی کل/پول حساب سقف فروش سهم نیست.
- پیش‌نمایش با ارسال یکی نیست: UI در اختلال ممکن است آخرین قدرت خرید نشست را fallback محاسباتی کند؛ چنین snapshotی مجوز ارسال نیست. preflight نزدیک ارسال باید دادهٔ همان account_id، broker، adapter و session را با تازگی پذیرفته‌شده بررسی کند.
- باقی‌ماندهٔ شواهد: Network stream payload برای تغییرات money نداریم؛ trigger/schema update دارایی portfolio در Network نداریم؛ freshness rule مفید یا timestamp پاسخ‌ها ثبت نشده؛ اتصال snapshot به prearm/send در مرحلهٔ ۱۰ باید کد و آزمون شود؛ حدود quantity نماد هنوز شکاف مورد ۳ است. این unknownها خواندن REST اولیه را باطل نمی‌کنند، اما تضمین لحظه‌ای را ثابت نمی‌کنند.

**وضعیت مورد ۴:** منبع و جداسازی داده بسته است: buyPowerT2 برای پول خرید، portfolio asset برای فروش، valid volume برای محدودیت تعداد نماد. مسیر manual Live تا get_purchase_power(account_id) پیدا شد. دو مانع کدی معلوم‌اند: cache service تا ۳۰ ثانیه اجازهٔ خواندن balance cache می‌دهد، و جمع preflight دستی commission را لحاظ نمی‌کند؛ بعد نیز M6 به get_buy_capacity از Broker نیاز دارد که اتصال مفید آن ثابت نشده است. stale snapshot یا fee-less calculation مجوز ارسال نیست. ادامهٔ اصلاح wiring و محاسبه در مراحل ۶ و ۱۰ انجام شود، با آزمون‌های offline و fail-closed.

### نتیجهٔ مورد ۵ — حدود و ظرفیت نماد

#### قرارداد مشاهده‌شده در JavaScript

| کنترل | ورودی و منطق ثبت‌شده | شاهد/سطح اطمینان | نتیجه |
|---|---|---|---|
| حداقل/حداکثر volume خرید | minValidBuyVolume و maxValidBuyVolume از MarketData؛ فرم با side=BUY همین جفت را به range تعداد می‌دهد. mapper stream کلیدهای min-valid-buy-volume و max-valid-buy-volume را به عدد تبدیل می‌کند. | JavaScript-only در main-JXOX7C46.js و chunk-miVgflIQ.js؛ مقدارهای UI سه نماد گزارش‌شده در buying-selling-capacity.md صرفاً مشاهدهٔ دستی کاربرند. | نقش داده معلوم است؛ producer واقعی در runtime (POST marketdata/v2 یا Lightstreamer symbol) Network-confirmed نیست. تبدیل +value || 0 یعنی مقدار خراب/صفر ممکن است به صفر map شود؛ صفر را نباید خودکار «حد مجاز نامحدود» معنی کرد. |
| حداقل/حداکثر volume فروش | minValidSellVolume و maxValidSellVolume جفت مستقل side=SELL است؛ فرم آن را با دارایی portfolio و محاسبهٔ حداقل مقدار فروش ترکیب می‌کند. | JavaScript-only؛ buying-selling-capacity.md داده‌جریان فرم را ثبت می‌کند. | mapping مقدار/سمت معلوم است؛ producer Network و معنای دقیق صفر/مفقود در قرارداد wire نامعلوم است. |
| سقف پولی خرید | پول حساب buyPowerT2 از مورد ۴؛ ماشین‌حساب maxQuantity را با قیمت/کارمزد/تنظیمات نماد و volume limits به دست می‌آورد. | REST پول Network-confirmed؛ فرمول client-side مستند. گیت manual Live از نظر مبلغ فقط price × quantity را می‌سنجد و fee را حذف می‌کند. | money cap جای maxValidBuyVolume نیست؛ هر دو باید برقرار باشند. برای Live، مبلغ با fee باید محاسبه شود. |
| سقف دارایی فروش | items[].asset برای همان symbolIsin از /assetmodule/api/performance؛ فرم maxQuantity فروش را از دارایی این نماد می‌گیرد و سپس volume range نماد نیز اعمال می‌شود. | endpoint/schema نمونه Network-confirmed؛ مصرف در UI JavaScript-only. freshness/update لحظه‌ای Network-confirmed نیست. | portfolio asset جای maxValidSellVolume نیست؛ هر دو باید برقرار باشند. مقدار ردیف مفقود یا stale مجوز فروش نمی‌دهد. |
| قدرت خرید نماد order-entry | JS سرویس getSymbolBuyPower(symbolIsin) به GET /orders/api/order/money/order-entry?symbolIsin=... می‌زند و buyingPower + sum(credits[].amount) را برای summary/help مصرف می‌کند. در dataflow موجود به range minQuantity/maxQuantity وصل نشده است. | JavaScript-only؛ در capture طبیعی بررسی‌شده پاسخ این endpoint نیامده است. | فعلاً این endpoint را منبع چهار حدود یا جایگزین buyPowerT2 حساب نمی‌گیریم؛ runtime/feature flag آن نامعلوم است. |

#### رفتار برنامه و گیت‌های ارسال

- BrokerInstrument فیلدهای minimum_order_quantity, lot_size, maximum_order_quantity_for_buy, maximum_order_quantity_for_sell را تعریف می‌کند. MofidInstrumentProvider مقدارهای حداکثر را از maxValidBuyVolume/maxValidSellVolume خام می‌خواند و minDealableCount را هم به minimum و هم lot size می‌گذارد؛ حداقل volumeهای صریح را به مدل نمی‌برد. این mapping برای مفید کامل/تأییدشده نیست و minimum quantity را نباید از minDealableCount با چهار valid-volume limit یکی دانست.
- Provider فعلی روی price limits، حداقل/حداکثر volume، tick، state و asset numeric/integer/order consistency validation انجام نمی‌دهد؛ تنها uniqueness و validation کمیسیون/نسبت را دارد. مقدارهای None، صفر، منفی، اعشاری، جابه‌جایی min/max یا پاسخ منقضی باید پیش از استفاده تعریف و fail-closed شوند.
- M6 OrderEngine برای BUY، broker.get_buy_capacity(...) و برای SELL، broker.get_sell_capacity(...) را صدا می‌زند. این ظرفیت broker-specific باید از دادهٔ معتبر حساب/نماد پیاده شود. وجود auth adapter و instrument provider به‌تنهایی این دو method یا registration Broker مفید را فراهم نمی‌کند. تا وقتی factory مفید و این دو مسیر account-scoped موجود و offline-tested نشده‌اند، ظرفیت M6 برای مفید تکمیل نیست.
- هیچ API واحدی همهٔ قیود را جایگزین نمی‌کند: BUY باید هم از سقف نماد بگذرد، هم هزینهٔ کل با commission <= قدرت خرید حساب باشد؛ SELL باید هم quantity <= asset قابل‌فروش همان نماد باشد، هم از حدود مجاز SELL نماد تجاوز نکند. حدود ناشناخته/صفرِ نامفسر، دارایی نامعلوم، یا market data stale باید BLOCKED بدهد.

**آنچه قطعی است:** منطق UI در bundle برای انتخاب limits سمت‌محور و ترکیب آن با account/portfolio معلوم است؛ سه نمونهٔ سقف نمایش‌داده‌شدهٔ کاربر (خودرو، غشهد، سیمکات) ثبت شده‌اند و نشان می‌دهند سقف میان نمادها فرق می‌کند، نه اینکه منبع Network آن ثابت شده باشد.

**آنچه هنوز مدرک کافی ندارد:** payload زندهٔ stream/REST حاوی چهار limit و type/unit آن؛ معنی مقدار صفر/مفقود؛ دادهٔ sellable asset تازه در لحظهٔ send؛ policy numeric validation و refresh؛ و پیاده‌سازی Broker مفید برای M6. این‌ها به‌عنوان gapهای مجزا می‌مانند، نه فرض مخفی.

**وضعیت مورد ۵:** منبع runtime چهار valid-volume limit بسته شد: capture زندهٔ Network در 2026-12-02 پاسخ `POST /symbols/api/marketdata/v2` را با هر چهار فیلد از نوع number نشان داد. منبع قدرت خرید نماد نیز همان روز با پاسخ زندهٔ `GET /orders/api/order/money/order-entry` و schema پاک‌سازی‌شده ثبت شد. معنای صفر/مفقود و freshness هنوز نیازمند policy fail-closed است؛ اتصال Broker-specific مفید به M6 هنوز انجام/تأیید نشده است. ظرفیت پولی حساب (`buyPowerT2`) و دارایی فروش همچنان ورودی‌های جدا باقی می‌مانند.

#### نتیجهٔ بررسی تکمیلی: ردیابی source و قرارداد M6

- **Source-side که از bundleها ثابت شد:** در chunk-miVgflIQ.js تابع o5(e,t) پیام خام symbol را به مدل client تبدیل می‌کند. اگر کلیدها حاضر باشند، min-valid-buy-volume، max-valid-buy-volume، min-valid-sell-volume، max-valid-sell-volume به چهار property متناظر تبدیل می‌شوند؛ state-code نیز از همان پیام map می‌شود. در همان تابع unary +value || 0 استفاده شده است. این شاهد، وجود mapper پیام symbol را ثابت می‌کند؛ اما به‌تنهایی نام Lightstreamer topic/subscription مخصوص symbol، حضور این کلیدها در یک پیام واقعی، wire type، واحد یا معنای صفر را ثابت نمی‌کند. schemaهای Lightstreamer قابل مشاهده در bundleهای بررسی‌شده bestlimit, marketsheet, marketsheet-details-buy, mts-command و index هستند؛ schema صریحی برای topic symbol با همین limits در موارد پیدا‌شده ثبت نیست.
- **REST در برابر stream:** سرویس REST GetMarketData در chunk-miVgflIQ.js از POST /symbols/api/marketdata/v2 استفاده می‌کند و مدل سادهٔ دیگری با symbolIsin, bestBuyQuantity, bestSellQuantity, lowPrice, highPrice می‌سازد. مدرک dataflow موجود این چهار valid-volume را از پاسخ REST تأمین نمی‌کند. نتیجهٔ دقیق: mapper پیام symbol در JS هست؛ نسبت آن با runtime stream/subscription و پاسخ واقعی نامعلوم است؛ REST marketdata منبع ثابت‌شدهٔ چهار حد نیست.
- **قرارداد M6 برنامه قطعی است:** OrderEngine BUY را به broker.get_buy_capacity(nsc_id, side_code, fund, price) و SELL را به broker.get_sell_capacity(...) می‌سپارد؛ خروجی باید ظرفیت تعدادی قابل مقایسه با quantity باشد و خطای API/داده باید BLOCKED شود. BrokerManager.get_for_account() factory حساب‌محور را لازم می‌داند و هر دو capacity method را در required_methods دارد. بنابراین تغییر لازم، پیاده‌کردن adapter ظرفیت در Broker مفید و ثبت account-scoped آن با provider سازگار است؛ تغییر مشترک OrderEngine, BrokerManager یا قرارداد آگاه لازم/مجاز نیست.
- **محدودیت اتصال فعلی:** brokers/mofid/auth_adapter.py فقط auth، پول و read-only symbol HTTPها را فراهم می‌کند؛ MofidInstrumentProvider نیز BrokerInstrument می‌سازد، اما آن را به Broker M6 متصل نمی‌کند و minValidBuyVolume/minValidSellVolume را در مدل فعلی حمل نمی‌کند. BrokerManager در constructor فقط آگاه را ثبت می‌کند. وجود auth adapter/provider به معنی broker M6 مفید نیست.

#### تسک دقیق برای بستن مورد ۵ (بدون تغییر استاندارد مشترک آگاه)

1. در brokers/mofid یک Broker مفید مستقل بساز و در composition مفید، factory و provider آن را account-scoped در BrokerManager ثبت کن؛ نمونهٔ مشترک آگاه را تغییر نده و هیچ fallback به آن نگذار.
2. get_buy_capacity را با fund از snapshot حساب همان account، price، commission معتبر، hidePrice، csize/حد معاملهٔ تأییدشده و سقف نماد محاسبه کن. affordability باید مبلغ نهاییِ commissionدار باشد؛ quantity خروجی از maxValidBuyVolume یا budget فراتر نرود. rounding/حدهای calculator به مورد ۶ ارجاع دارند و تا بستن آن‌ها از حدس استفاده نکن.
3. get_sell_capacity را از holdings قابل‌فروش همان account و همان ISIN به‌علاوهٔ سقف valid sell نماد محاسبه کن. قدرت خرید پولی حساب برای SELL استفاده نشود.
4. پیش از پذیرش provider data، شناسهٔ نماد و uniqueness، integer بودن quantity limits، min<=max، مقدار مثبت/صفر طبق semantics تأییدشده، bounds/tick معتبر و freshness را validate کن. تا semantics producer معلوم نشده، missing/zero/invalid limits باید خطای ظرفیت بدهند و سفارش را BLOCK کنند، نه «نامحدود» معنی شوند.
5. این adapter باید از یک منبع رسمی/قابل ردیابی همان account-owned session، snapshotهای پول/دارایی و provider نماد استفاده کند. اگر source زندهٔ limits هنوز network-confirmed نیست، برای Live از آن استفاده نکن؛ فقط contract/interface و fake-data offline tests را آماده کن.
6. معیار پذیرش: BrokerManager برای مفید یک broker/provider مستقل به‌ازای account بسازد؛ M6-C و M6-D فقط همان Broker مفید را صدا بزنند؛ مخلوط‌کردن حساب‌ها/کارگزاری‌ها و استفاده از آگاه صفر باشد؛ نتیجهٔ capacity بر اساس دقیقاً min/max نماد، قدرت خرید/دارایی و commission محدود شود؛ داده یا session نامعتبر fail-closed شود؛ تست fake/offline برای سقف، کف، affordability، دارایی فروش، دادهٔ missing/invalid و account isolation موفق باشد.

**شاهد runtime producer:** پاسخ REST طبیعی `marketdata/v2` اکنون هر چهار limit را با type عددی تأیید می‌کند؛ دیگر نیاز نیست برای اثبات wire fields منتظر payload stream بمانیم. schema/topic دقیق پیام Lightstreamer و semantics صفر/مفقود هنوز Unknown هستند و فقط اگر مصرف مستقیم stream لازم شد باید جداگانه بررسی شوند. هیچ سفارش آزمایشی برای استخراج انجام نشود.

### مرحلهٔ 3 — calculator، affordability و ظرفیت

- **شامل:** موارد 4، 5 و 6؛ commission، hide price، csize، حد معامله، limits، پول حساب، asset و فرمول نهایی.
- **منابع:** `buying-selling-capacity.md`, `mofid-order-configuration-roadmap.md`, فایل‌های JS calculator/provider و نمونه‌های ثبت‌شده.
- **خروجی:** جدول ورودی/فرمول/rounding/نوع ابزار/سمت و ارتباط پیش‌نمایش با preflight ارسال.
- **بستن مرحله:** هر فرمول به bundle/version و شواهد نمونه ارجاع داشته باشد؛ مقدار ثابت یا واحد نامعلوم تعمیم داده نشود.

### نتیجهٔ مورد ۶ — کمیسیون و محاسبه

#### دامنه و سطح شواهد

این قرارداد برای سفارش عادی در فرم stock-details و نمونه‌های موجود BUY سهم عادی و BUY صندوق طلاست. دادهٔ sampleهای کاربر، گزارش تصویری در `brokers/mofid/MofidDoc.md` و bundle محلی `brokers/mofid/documentation/JavaScript/main-JXOX7C46.js` کنار تجربه‌های ثبت‌شده در `دانش اتصال به مفید.md` بررسی شدند. bundle build/deploy ID قابل‌اتصال به session Network ندارد؛ بنابراین نتایج JavaScript-only هستند و نباید بی‌قید به هر نسخه/نوع ابزار تعمیم داده شوند.

#### زنجیرهٔ محاسبه در bundle

| جزء | یافتهٔ قابل اثبات | سطح شاهد/محدودیت |
|---|---|---|
| نرخ سفارش | `Commission()` از `OrderSide()` و `Symbol()` می‌خواند و مقدار عددی `symbol[Ar$3[side]]` را برمی‌گرداند؛ نگاشت `Ar$3`: BUY → `buyCommission` و SELL → `sellCommission`. | JavaScript-only، dataflow مستقیم بسته شد؛ نرخ side-specific از شیء همان نماد است، نه مقدار ثابت عمومی. |
| ورودی‌های محاسبه | `quantity`, `price`, `Commission()`؛ برای BUY مقدار `hidePrice` از `rt$5[BUY]` و برای هر دو سمت `csize` (پیش‌فرض ۱) به `pCt` می‌رود. | JavaScript-only call-site دقیق در `main-JXOX7C46.js`; `hidePrice` فقط برای BUY در `rt$5` تعریف است. |
| total نهایی (`pCt`) | تعریف واقعی در `chunk-CcbyFaDJ.js`: BUY → `ceil(q × (p × (1 + rate) + hidePrice) × csize)`؛ SELL → `floor(q × (p × (1 − rate)) × csize)`. اگر price صفر/نامعتبر باشد خروجی صفر است. BUY اضافهٔ `hidePrice` را به ازای هر واحد داخل پرانتز می‌آورد؛ SELL `hidePrice` ندارد. | JavaScript-only، بدنه و rounding مستقیم پیدا شد. این تابع خودش `totalValue` را می‌سازد؛ در BUY round-up و در SELL round-down روی کل حاصل اعمال می‌شود. |
| تبدیل بودجه به تعداد | `ao$3`: BUY → `floor(budget / (price × (1 + rate) + hidePrice) / csize)`؛ SELL → `ceil(value / (price × (1 − rate)))`. سپس `Mi$4` سقف را اعمال و مقدار را به مضرب `minDealableCount` رو به پایین می‌برد؛ پایین‌تر از گام، صفر می‌دهد. | JavaScript-only. این محاسبهٔ تعداد از total order جداست: خرید floor و فروش ceil قبل از clamp گام. |
| fee نمایشی | `zt$6(rate, price, quantity, csize)` برابر `Math.round(rate × price × quantity × csize)` است و برای ردیف «کارمزد معامله» نمایش داده می‌شود. | JavaScript-only؛ fee نمایشی با `Math.round` است، اما مقدار ارسالی `commission` نرخ است و `totalValue` با `pCt` محاسبه می‌شود. این fee نمایشی را نباید از total کم/زیاد کرد بار دوم. |
| rounding مبلغ کل | `pCt` مستقیماً BUY total را `ceil` و SELL proceeds را `floor` می‌کند؛ fee نمایشی مستقل با `Math.round` است. | تعریف bundle این جهت را مستقیم ثابت می‌کند و با تجربهٔ کاربر (BUY up / SELL down) هم‌جهت است. |
| payload سفارش عادی | سازندهٔ سفارش مقدار `commission: this.Commission()` یعنی نرخ کسری نماد متناظر با side و `totalValue: this.computedTotalComputedExpense()` یعنی حاصل `pCt` را می‌گذارد. | JavaScript call-site و Network payload پاک‌سازی‌شده هر دو type عددی را نشان می‌دهند؛ نمونه‌های سهم/صندوق نشان می‌دهند commission نرخ کسری است، نه مبلغ ریالی. |
| تفاوت total و fee نمایشی | گردکردن `ceil` برای BUY و `floor` برای SELL در تعریف `pCt` مستقیماً روی مبلغ کل/خالص سفارش اعمال می‌شود. ردیف fee نمایشی از `zt$6` و `Math.round` می‌آید. | این تفکیک از دو تابع واقعی bundle به دست آمده؛ عنوان «fee قراردادی» برای `ceil/floor` دقیق نبود، چون `pCt` حاصل کل سفارش را گرد می‌کند. |
| نمونهٔ خرید سهم | `MofidDoc.md` نرخ ضمنی یک نمونه را حدود `0.003632` گزارش می‌کند؛ مبلغ ناخالص، fee و total نمایشی به‌صورت تصویری گزارش شده‌اند و total یک ریال با جمع سادهٔ دو مقدار نمایش‌داده‌شده اختلاف دارد. | گزارش تصویر/محاسبهٔ مشتق‌شده، نه Network-confirmed برای همان اعداد؛ منشأ اختلاف یک‌ریالی صریحاً حل نشده است. نرخ ضمنی فقط همان نمونه است. |
| نمونهٔ خرید صندوق طلا | کاربر نمونهٔ request پاک‌سازی‌شده با commission و totalValue را داده است؛ تجربهٔ دانش اتصال تصریح می‌کند commission و `orderFrom` سهم و صندوق را یکی نگیریم. | Network-observed sample برای payload؛ نمونهٔ عددی با فرض `csize=1` و `hidePrice=0` با فرمول BUY و `ceil` سازگار است. چون snapshot هم‌زمان metadata نماد در این نمونه نداریم، این تطبیق مقدار واقعی csize/hidePrice صندوق را مستقلاً اثبات نمی‌کند و نرخ/منبع صندوق به سهام تعمیم داده نمی‌شود. |

#### معنای commission و totalValue در payload نمونه

در payload سفارش عادی، `commission` خود نرخ کسری از مشخصات نماد است؛ فیلد مبلغ کل `totalValue` جداست. `Commission()` در bundle همان side field را از نماد انتخاب می‌کند. پس `commission` را نباید با مبلغ fee ریالی جایگزین کرد یا fee نمایشی را دوباره به total افزود. فرمول `pCt` محاسبهٔ مبلغ نهایی را نشان می‌دهد، اما خود به‌تنهایی ثابت نمی‌کند fee ارسالی جداگانه‌ای به‌صورت ریالی ساخته می‌شود.

فرمول دقیق total از تعریف `pCt` است:

```text
BUY totalValue  = ceil(quantity × (price × (1 + buyCommissionRate) + hidePrice) × csize)
SELL totalValue = floor(quantity × price × (1 − sellCommissionRate) × csize)
```

`hidePrice` فقط در مسیر BUY استفاده می‌شود. در محاسبهٔ budget-to-quantity تابع جدا `ao$3` به کار می‌رود؛ بنابراین rounding تعداد را با rounding total اشتباه نگیریم. این فرمول مربوط به فرم عادی است و نباید به اختیار/الگوهای پیچیده بدون call-site مستقل تعمیم داده شود.

#### قواعدی که می‌توان ثبت کرد

- `buyCommission` و `sellCommission` فیلدهای side-specific همان نمادند؛ عدد ثابت `0.003712` قانون عمومی نیست. `دانش اتصال به مفید.md` هم هشدار می‌دهد نرخ/rounding را بدون تطبیق نوع نماد و bundle فعال تعمیم ندهیم.
- خریدِ بودجه‌ای: تعداد ابتدا با floor محاسبه و بعد بر سقف نماد و گام `minDealableCount` محدود می‌شود. فروشِ مبلغ‌محور: تابع تعداد ابتدا ceil می‌کند و helper گام بعداً مقدار را محدود می‌کند.
- محاسبهٔ total سفارش عادی: `pCt` برای BUY کل مبلغ قابل پرداخت را رو به بالا و برای SELL خالص مبلغ را رو به پایین گرد می‌کند. `zt$6` تنها رقم fee در UI را nearest-round می‌کند.
- BUY affordability باید `totalValue` commissionدار را با قدرت خرید حساب بسنجد، نه فقط `price × quantity`. SELL quantity باید با دارایی نماد کنترل شود؛ قرارداد مالیات/کسورات SELL فراتر از نرخ `sellCommission` از این تابع به‌تنهایی ثابت نمی‌شود.

#### مرزهای شواهد (خارج از مانع بستن قرارداد محاسباتی)

- در نمونهٔ تصویری سهم، رقم fee نمایشی و total با جمع دستی یک ریال اختلاف دارند. چون fee نمایشی از `zt$6` و total از `pCt` محاسبه می‌شوند، این اختلاف به‌تنهایی تناقض فرمول نیست؛ مقادیر دقیق metadata همان لحظه برای بازسازی علت اختلاف در دسترس نیست. اختلاف نمونه حفظ می‌شود و به‌عنوان قاعدهٔ عمومی گردکردن fee ثبت نمی‌شود.
- نمونهٔ صندوق طلا با فرض‌های اعلام‌شده با فرمول BUY سازگار است، اما metadata هم‌زمان آن برای اثبات مستقل `csize` و `hidePrice` موجود نیست. این محدودیت، دامنهٔ تعمیم نمونه را محدود می‌کند و فرمول client-side را تغییر نمی‌دهد.
- این مرحله وجود مالیات یا کسورات SELL خارج از `sellCommission` و قرارداد محاسبات ابزارهای دیگر را تعیین نمی‌کند؛ آن‌ها برای دامنهٔ جداگانه deferred هستند.

**وضعیت مورد ۶: تکمیل شد برای قرارداد محاسبات فرم عادی در دامنهٔ شواهد این roadmap.** bundle منبع side-specific commission و فرمول‌های `totalValue`، تبدیل بودجه به تعداد و fee نمایشی را مستقیماً نشان می‌دهد؛ payload نمونه نیز نرخ کسری را در `commission` و مبلغ محاسبه‌شده را در `totalValue` جدا می‌کند. فرمول و قواعد rounding دیگر unknown نیستند. محدودیت‌های نمونهٔ سهم/صندوق و دامنه‌های deferred بالا ثبت شده‌اند و مانع تکمیل این قرارداد محدود نیستند.

### مرحلهٔ 4 — payload ثبت سفارش و پاسخ اولیه

- **شامل:** موارد 7 و 8؛ schema و mapping سفارش، enum، `orderFrom`, نتیجه business، خطا و UNKNOWN.
- **منابع:** `orders.md`, `network-discovery.md`, `api-catalog.md`, `MofidDoc.md`, bundle اصلی و payload پاک‌سازی‌شدهٔ نمونهٔ کاربر.
- **خروجی:** قرارداد جدا برای هر نوع ابزار/سمت داخل scope، ماتریس fieldها، پاسخ‌های success/reject و قواعد عدم retry.
- **محدودیت:** فقط تحلیل مستند و شواهد موجود؛ هیچ سفارش آزمایشی یا replay برای تکمیل schema انجام نشود.

### نتیجهٔ مورد ۷ — payload سفارش عادی
#### دامنهٔ بسته‌شدن این مورد

این مورد به سفارش عادی **سهام با اعتبار روزانه** محدود است. صندوق طلا، ابزارهای دیگر و اعتبارهای غیروزانه (ValidToDate, ValidToCancellation, ExecuteAndRemove, Week, Month, SharedDueDate) خارج از دامنه‌اند؛ در صورت نیاز باید قراردادشان جداگانه با شاهد مستقل تکمیل شود.


#### منابع و سطح شواهد

- **Network-observed:** `brokers/mofid/documentation/Documentation/network-discovery.md`، بخش «Schema پاک‌سازی‌شدهٔ درخواست و پاسخ اولیه»، ثبت دستی طبیعی به `POST /core/api/v2/order` با body تودرتوی `{order:{...}}`. این مشاهده method/path و نوع دادهٔ فیلدهای نمونه را ثابت می‌کند، نه requiredness رسمی همهٔ شاخه‌ها.
- **نمونهٔ کاربر:** نمونهٔ پاک‌سازی‌شدهٔ سفارش سهم و پاسخ اولیهٔ گزارش‌شده؛ مقادیر حساس/واقعی در این roadmap تکرار نمی‌شوند. نمونهٔ صندوق خارج از این مورد است.
- مسیر POST با `orders.md` نیز به‌صورت JavaScript-only فهرست شده است؛ مشاهدهٔ Network در `network-discovery.md` مستقل از آن است.

#### ماتریس فیلدها

| فیلد | نوع/جایگاه مشاهده‌شده | مقدار/نحوهٔ ساخت در bundle فرم عادی | وضعیت قراردادی و مرز ادعا |
|---|---|---|---|
| `order` | object والد | wrapper درخواست ثبت عادی؛ body به‌شکل `{order: model}` | Network-observed برای نمونه؛ requiredness رسمی wrapper در همهٔ نوع‌ها نامعلوم است. |
| `side` | number داخل `order` | `OrderSide().type` | دانش پروژه در «دانش اتصال به مفید.md»/`MofidDoc.md` نگاشت گزارش‌شدهٔ `0=BUY`, `1=SELL` را ثبت می‌کند؛ با دادهٔ گزارش معاملات در `MofidDoc.md` سازگار است. Network body خام در این roadmap پاک‌سازی شده و producer فرم مقدار نمادین را می‌گیرد؛ پس wire mapping شواهد مستند پروژه دارد، اما به‌عنوان تعریف رسمی backend یا capture خام مستقل ادعا نمی‌شود. |
| `validityDate` | string/date-like، شرطی | برای `Day=0` مقدار `undefined` می‌ماند و property در JSON حذف می‌شود. | JavaScript-only؛ اعتبارهای غیروزانه خارج از scope فعلی‌اند. |
| `createDateTime` | string | `new Date(Date.now()).toLocaleString()` | JavaScript-only؛ timestamp محلی با قالب locale مرورگر، نه ISO ثابت. Network نمونه نیز string دارد. timezone/قالب دقیق وابسته به محیط است؛ فیلد server-required بودنش ثابت نشده. |
| `commission` | number | `Commission()`؛ نرخ نماد متناظر با side (`buyCommission` یا `sellCommission`) | Network نمونه و JS سازنده آن را نشان می‌دهند؛ نرخ کسری است، نه مبلغ fee. مقدار ثابت عمومی نیست؛ جزئیات فرمول در نتیجهٔ مورد ۶ ثبت است. |
| `orderModelType` | number | برای فرم عادی مقدار `oms` | JavaScript enum: `oms=1`, `draft=2`, `ipo=3`, `algorithm=4`, `option=5`, `offline=6`, `etfSubscription=7`. فرم عادی مقدار ۱ می‌سازد. این enumهای client هستند؛ ارسال سایر مدل‌ها از endpoint/body فرم عادی نتیجه نمی‌شود. |
| `orderFrom` | number | mapper آماده‌سازی OMS مقدار را از platform می‌سازد: دسکتاپ `OrbisDesktop=34` و موبایل `OrbisMobile=33`. | JavaScript-only؛ نمونهٔ سهم دسکتاپ با 34 سازگار است؛ مقدار از نوع نماد استنتاج نمی‌شود. |

#### enumهای قابل استخراج از bundle

| enum | نگاشت client در bundle | حد اطمینان |
|---|---|---|
| `orderModelType` | `oms=1`, `draft=2`, `ipo=3`, `algorithm=4`, `option=5`, `offline=6`, `etfSubscription=7` | JavaScript-only؛ فقط `oms=1` در سازندهٔ فرم عادی این endpoint دیده شده. |
| `validityType` | `Day=0`, `ValidToDate=1`, `ValidToCancellation=2`, `ExecuteAndRemove=3`, `Week=5`, `Month=6`, `SharedDueDate=99` | JavaScript-only؛ نمونهٔ Network پاک‌سازی‌شده برای مقدار مشخص validity در دست نیست. بعضی validityها قبل از submission به `ValidToDate` نگاشت می‌شوند. |
| `orderFrom` | `None=0`, `Supervisor=1`, `EasyTrader=22`, `OrbisMobile=33`, `OrbisDesktop=34`, `OrbisAdmin=35`, `System=100`, `OfflineOrbis=101`, `OrbisAlgo=102`, `AlgoGroup=103`, `AlgoMarketMaker=104`, `OrbisOptionMobile=110`, `OrbisOptionDesktop=111`, `OrbisOptionAdmin=112`, `MarketMaker=200`, `OnlineTitan=300` | JavaScript-only؛ enum گسترده‌تر از scope فرم عادی است. mapper عادی فقط platform و option را برای ساخت مقدار استفاده می‌کند؛ سایر اعداد را برای ارسال عادی انتخاب نکنید. |
| `side` | مقادیر نمادین client `Buy` و `Sell` در منطق فرم | `0=BUY`, `1=SELL` طبق گزارش پروژه و MofidDoc؛ wire mapping مستند شده اما تعریف رسمی backend نیست. |
#### مرز نمونه و نگاشت برنامه
- نمونهٔ Network سهم body فرم عادی را دارد. مطابق `دانش اتصال به مفید.md`، commission از نماد و سمت همان سفارش می‌آید و نباید نرخ ثابت عمومی فرض شود؛ `orderFrom` از بستر/مسیر اجرا می‌آید.
- هنوز mapping اجرایی از مدل داخلی `Trading_bot Order` به همهٔ فیلدهای wire مفید با code path کارگزاری پیاده و آزموده نشده؛ این سند قرارداد استخراج است و تغییر کد/اتصال انجام نمی‌دهد. برای پیاده‌سازی باید mapper مستقل Mofid این فیلدها را بسازد و از adapter آگاه جدا بماند.

#### مرزهای باز و معیار تکمیل دامنهٔ فعلی

1. **تکمیل شد برای scope بالا:** schema پاک‌سازی‌شدهٔ Network، producer فرم عادی JavaScript، فیلدهای commission/total و mappingهای client ثبت شدند.
2. برای `Day=0`، producer `validityDate` را `undefined` می‌کند و JSON آن property را حذف می‌کند؛ پس payload روزانه این فیلد را ندارد.
3. mapper فرم عادی `orderFrom` را از بستر اجرا می‌سازد: دسکتاپ `OrbisDesktop=34` و موبایل `OrbisMobile=33`. این با نمونهٔ سهم دسکتاپ سازگار است؛ مقدار از نوع نماد استنتاج نمی‌شود.
4. نگاشت سمت طبق گزارش پروژه `0=BUY`, `1=SELL` است؛ سطح شاهد آن فایل دانش و `MofidDoc.md` است، نه تعریف رسمی backend.
5. mapping نهایی به مدل داخلی برنامه و تست integration متعلق به مرحلهٔ پیاده‌سازی است؛ این roadmap فقط قرارداد مفید را ثبت می‌کند.

**وضعیت مورد ۷: قرارداد استخراج‌شده برای سفارش عادی سهام با اعتبار روزانه.** payload و نگاشت‌های client ثبت شده‌اند؛ سمت BUY/SELL بر اساس سفارش ورودی حفظ می‌شود. صندوق و اعتبارهای غیروزانه خارج از دامنه‌اند؛ این نتیجه آمادگی اتصال زنده را اعلام نمی‌کند.

- **دامنه:** قرارداد صف برای سفارش عادی سهامِ خرید/فروش است. قرارداد ابزارهای دیگر (صندوق، آپشن، عرضهٔ اولیه و سفارش خاص) از این شواهد تعمیم داده نمی‌شود.
- **منابع بررسی‌شده:** JavaScript مفید در `brokers/mofid/documentation/JavaScript/main-JXOX7C46.js`، قرارداد `brokers/mofid/documentation/Documentation/orders.md`، و مسیرهای `core/order_queue.py`, `core/order_queue_adapter.py`, `core/dispatch_core.py`, `ui/schedule_dispatcher.py`.
- **شاهد مفید:** دو درخواست طبیعی کاربر به `POST /core/api/v2/order` جداگانه ارسال شدند و هر کدام پاسخ business مستقل داشتند. این وجود submit تکی را ثابت می‌کند، نه موفقیت سفارش؛ هر دو پاسخ به‌علت محدودهٔ زمانی رد شدند. JavaScript همچنین `POST /core/api/order/batchCreate` را نشان می‌دهد، اما schema بدنه، نگاشت پاسخ، ترتیب، atomicity و partial success آن از شواهد فعلی نامعلوم است.
- **تصمیم قراردادی نسخهٔ اول:** حداکثر یک درخواست مفید برای هر حساب در هر نوبت ارسال؛ هر درخواست به‌ترتیب برنامه از endpoint تک‌سفارش `POST /core/api/v2/order` فرستاده می‌شود. حساب تکراری در plan باید پیش از اولین POST تشخیص داده و رد شود. API گروهی مفید خارج از دامنه است.

#### توالی قراردادی صف تا نتیجه

```mermaid
sequenceDiagram
    actor U as کاربر یا تریگر زمان‌بندی
    participant Q as صف برنامه
    participant A as Queue Adapter و Planner
    participant D as Dispatch Core
    participant E as Order Engine و گیت‌ها
    participant M as مفید
    U->>Q: انتخاب/زمان ارسال
    Q->>A: ورودی‌های انتخاب‌شده با account و broker صریح
    A->>D: یک ExecutionPlan مرتب
    D->>D: پیش‌حل منابع حساب/کارگزاری و providerها
    loop هر ورودی صف به ترتیب plan، یک submit به مقصد خودش
        D->>E: اجرای یک سفارش و گیت‌های آن
        E->>M: POST /core/api/v2/order (فقط اگر گیت‌ها اجازه دهند)
        M-->>E: پاسخ business همین سفارش
        E-->>D: نتیجهٔ همین سفارش
    end
    D-->>Q: نتایج هر سفارش + خلاصهٔ کل
```

#### ماتریس قرارداد و شواهد

| موضوع | قرارداد مستند برنامه | شاهد مفید/وضعیت |
|---|---|---|
| اندازهٔ ارسال | در هر نوبت، حداکثر یک ورودی برای هر account_id مجاز است؛ تکرار حساب پیش از ارسال رد می‌شود. هر حساب یک اجرای OrderEngine و یک submit تکی دارد. | مفید POST /core/api/v2/order؛ batch خارج از دامنه است. |
| ترتیب و cadence | Dispatch Core بر execution_order ترتیبی می‌چرخد؛ cadence/زمان‌بندی متعلق به trigger/dispatcher برنامه است. | کد برنامه؛ برای submit تک‌به‌تک، batch API کارگزاری لازم نیست. |
| جداسازی مقصد | هر QueueEntry account_id و broker_name صریح دارد؛ schedule dispatcher بر اساس زوج مقصد گروه می‌سازد و dispatch binding را دوباره تطبیق می‌دهد؛ مقصد از نماد حدس زده نمی‌شود. | قرارداد برنامه؛ routing مفید از نشست account-scoped برنامه می‌آید، نه از body order. |
| آماده‌سازی | Dispatch Core همهٔ زوج‌های حساب/کارگزاری و providerها را قبل از اولین اجرای سفارش resolve می‌کند؛ خطای resolve بیرونی fail-closed است | کد برنامه |
| شکست یک سفارش | نتیجه به sequence خودش وصل است؛ خلاصهٔ plan در صورت شکست BLOCKED/partial است و نتیجهٔ هر ردیف جدا می‌ماند. | پاسخ مفید per-request است؛ رفتار batch مفید خارج از دامنه. |
| خطای سراسری | exception بیرونی می‌تواند پیش از تکمیل همهٔ sequenceها dispatch را fail کند؛ ورودی‌های اجرا‌نشده نباید success تلقی شوند | کد برنامه |
| timeout پس از شروع POST | همان attempt UNKNOWN می‌شود و retry خودکار ندارد تا duplicate ایجاد نشود. | سیاست برنامه؛ timeout مفید در capture آزمایش نشده و قرارداد آن در بخش ۸ است. |
| تفسیر پاسخ | HTTP status و business result هر سفارش جدا بررسی می‌شوند؛ HTTP 200 به تنهایی success نیست. | پاسخ مفید per-order شامل isSuccessful/id/message/omsError است. |
| API batch مفید | در این روش استفاده نمی‌شود؛ در هر نوبت فقط یک ورودی برای هر حساب با endpoint تک‌سفارش ارسال می‌شود. | schema/atomicity batchCreate ناشناخته و خارج از دامنه است. |
| معنای ارسال صف | هر ورودی plan یک تلاش submit است؛ پاسخ اولیهٔ موفق به معنی اجرای معامله نیست؛ نتایج per-order حفظ می‌شوند. | قرارداد برنامه و response مفید؛ نتیجهٔ نهایی OMS/بورس خارج از این مورد است. |

**نتیجهٔ مورد ۹:** در مرحلهٔ سرخطی هر حساب حداکثر یک سفارش در هر نوبت دارد. سفارش حساب‌ها با مقصد صریح، به‌ترتیب plan و از درخواست تک‌سفارش مفید اجرا می‌شود؛ تکرار یک account_id در همان plan پیش از ارسال رد می‌شود. نتیجهٔ هر حساب مستقل است. اتصال adapter مفید در مورد ۱۰ جداگانه بررسی می‌شود.

### نتیجهٔ مورد ۸ — پاسخ اولیه، خطا و timeout

#### دامنه و شواهد

این بخش فقط پاسخ اولیهٔ `POST /core/api/v2/order` برای سفارش عادی سهام را پوشش می‌دهد؛ وضعیت نهایی OMS/بورس و fill خارج از scope است. در `network-discovery.md` یک پاسخ HTTP 200 با `isSuccessful=false`، شناسهٔ خالی و پیام محدودیت زمانی ثبت شده است. کاربر نیز یک پاسخ موفق اولیه با `isSuccessful=true` و شناسهٔ پر گزارش کرده است؛ آن را گزارش کاربر می‌دانیم، نه capture مستقل.

در `main-JXOX7C46.js`، wrapper در HTTP 429 پاسخ محلی ناموفق با پیام محدودیت می‌سازد و خطاهای HTTP را به `isSuccessful=false` و `message` تبدیل می‌کند. effect سفارش عادی در خطای transport نیز fallback با `isSuccessful=false` می‌سازد. این fallback خطای انتقال را از رد تجاری قطعی جدا نمی‌کند؛ ممکن است POST رسیده و پاسخ گم شده باشد.

#### تفسیر امن

- HTTP 200 به‌تنهایی موفقیت نیست؛ نتیجهٔ business را از `isSuccessful` بخوان.
- `isSuccessful=true` فقط پاسخ اولیهٔ موفق را نشان می‌دهد، نه پذیرش نهایی بورس یا انجام معامله؛ شناسه را همراه همان تلاش نگه دار.
- `isSuccessful=false` در body کاملِ پاسخ‌گرفته‌شده، رد business همان درخواست است؛ `message` و `omsError` را برای همان حساب حفظ و گزارش کن. اگر پیام محدودیت زمانی باشد، آن حساب «رد شد؛ ارسال نشد» است و retry خودکار ندارد. ارسال دوباره فقط با اقدام تازهٔ کاربر در زمان مناسب انجام می‌شود.
- `isSuccessful=true` یعنی مفید پاسخ اولیهٔ موفق و شناسهٔ سفارش را برگردانده؛ آن را برای همان حساب «پاسخ اولیهٔ موفق/ثبت اولیه» گزارش کن. این وضعیت به‌تنهایی پذیرش نهایی بورس یا انجام معامله نیست.
- پس از شروع POST، timeout، قطع connection، پاسخ ناقص و parse failure را `UNKNOWN` بدان و خودکار دوباره نفرست. فقط با correlation معتبر و مسیر read-only مجاز بررسی کن.
- HTTP 429 را رد قطعی بدان فقط وقتی همان پاسخ 429 برای همان درخواست دریافت شده باشد؛ پیام محلی یا exception کلی کافی نیست.

برای قرارداد پاسخ اولیهٔ سهام، شواهد موجود کافی‌اند و DevTools MCP فعلاً لازم نیست. اگر بعداً لازم شد timeout یا خطای دیگری را دقیق‌تر ببندیم، capture طبیعی و پاک‌سازی‌شدهٔ status/body و مرحلهٔ قطع لازم است؛ برای تولید خطا سفارش تازه یا replay انجام نشود.

**وضعیت مورد ۸: تکمیل شد برای پاسخ اولیهٔ سفارش عادی سهام.** پاسخ موفق، رد business و خطای انتقال از هم تفکیک شده‌اند؛ timeout پس از شروع POST برابر UNKNOWN و بدون retry خودکار است. پذیرش نهایی OMS/بورس و fill خارج از دامنه و تأییدنشده‌اند.

### نتیجهٔ مورد ۱۰ — اتصال صف برنامه به Broker مفید

#### وضعیت کد فعلی

- مسیر عمومی برنامه از صف/Planner به `DispatchCore` و `OrderEngine` می‌رود؛ `DispatchCore` برای هر sequence مقصد حساب/کارگزاری را resolve می‌کند و `OrderEngine` نقطهٔ نهایی `broker.place_order(...)` را فراخوانی می‌کند.
- `brokers/manager.py` به‌طور پیش‌فرض فقط آگاه را ثبت می‌کند. `get_for_account()` برای ساخت بروکر مجزا به factory معتبر نیاز دارد.
- `ui/main_window.py` مفید را در `AuthenticationService` با `MofidAuthenticationAdapter` سیم‌کشی می‌کند. این adapter ورود و snapshot قدرت خرید دارد؛ قرارداد `Broker.place_order()` را پیاده نمی‌کند.
- `MofidInstrumentProvider` هویت و جزئیات نماد را فقط‌خواندنی می‌خواند؛ Broker مفید با `place_order`, ظرفیت‌های خرید/فروش و وضعیت معاملاتی در مسیر BrokerManager مشاهده نشد.
- بنابراین checkout فعلی ثابت نمی‌کند سفارش صف به `POST /core/api/v2/order` مفید می‌رسد. submitهای دستی از UI مفید شاهد end-to-end برنامه نیستند.

#### قرارداد هدف اتصال

1. در هر plan حداکثر یک سفارش برای هر حساب باشد؛ هر ورودی `account_id` و `broker_name=مفید` صریح خود را حفظ کند؛ تکرار حساب پیش از ارسال رد شود و fallback به آگاه یا حساب دیگر ممنوع باشد.
2. `BrokerManager` برای مفید factory مستقل حساب‌محور داشته باشد؛ هر حساب instance و نشست خودش را مصرف کند.
3. `MofidBroker.place_order()` سفارش عادی سهام را با قراردادهای موارد ۶ تا ۸ به `POST /core/api/v2/order` بفرستد و پاسخ تجاری را به همان sequence برگرداند. timeout پس از شروع درخواست `UNKNOWN` بماند و خودکار retry نشود.
4. از وضعیت نمادی که برنامه از بورس خوانده و وضعیت‌های مجاز ثبت‌شده در مورد ۳ استفاده شود؛ وضعیت غایب/ناشناخته یا غیرمجاز، و حدود نماد حیاتیِ نامعتبر ارسال را متوقف کند. قدرت خرید پس از ورود همان حساب نمایش داده می‌شود و مسئول رعایت سقف با احتساب کمیسیون، طبق تصمیم محصول، کاربر است؛ آن را کنترل خودکار یا تضمین عدم تجاوز معرفی نکن. دارایی فروش خارج از دامنهٔ این مرحله است. مجوز Live باید برقرار باشد.
5. هر ورودی plan مطابق بخش ۹ به‌ترتیب و با یک POST مستقل به broker مقصد خودش برود؛ نتیجهٔ هر sequence جدا ثبت شود.
6. معیار پذیرش آفلاین: route مفید انتخاب می‌شود، آگاه فراخوانی نمی‌شود، برای هر حساب بیش از یک سفارش ارسال نمی‌شود، account binding حفظ می‌شود، و نتیجهٔ مستقل هر حساب به‌صورت ارسال‌نشده/ردشده/پاسخ اولیهٔ موفق/UNKNOWN ثبت می‌شود. timeout retry ندارد. پاسخ اولیهٔ موفق، پذیرش نهایی بورس یا fill را ثابت نمی‌کند.

**وضعیت مورد ۱۰: قرارداد و نقشهٔ پیاده‌سازی مشخص شد؛ مورد اجرایی بسته نیست.** در checkout فعلی Broker مفید، ثبت آن در `BrokerManager` و عبور واقعی صف تا sender مفید موجود/اثبات‌شده نیست. این مرحله فقط استخراج قرارداد است؛ اجرای اتصال باید با تسک پیاده‌سازی محدود و بازبینی مستقل دنبال شود.

### مرحلهٔ 6 — قرارداد نهایی و handoff برای پیاده‌سازی

- **شامل:** جمع‌بندی موارد 1 تا 10، files-to-change و tests.
- **خروجی:** پروندهٔ قرارداد قابل ارجاع؛ قابلیت‌های Supported/Deferred/Unknown؛ فهرست فایل دقیق هر تسک پیاده‌سازی و معیار پذیرش.
- **بستن مرحله:** هیچ wire field یا رفتار safety-critical لازم برای scope پیاده‌سازی بی‌شاهد نمانده باشد؛ unknownهای غیرمانع صریحاً deferred شوند. اگر موارد لازم بازند، فقط همان gapها را در مرحلهٔ مشخص‌شده تکمیل کن.

## چک‌لیست قرارداد نهایی برای اجازهٔ پیاده‌سازی

- [ ] scope نوع دارایی/سمت/نوع سفارش روشن است.
- [ ] روش احراز هویت، runtime حساب، انقضا و رفتار خطا برای همان scope مستند است.
- [ ] نگاشت یکتای instrument و تمام ورودی‌های وضعیت/قیمت/حدود لازم شاهددارند.
- [ ] منبع و تازگی قدرت خرید و دارایی، و تفکیک آن‌ها از ظرفیت تعداد روشن است.
- [ ] فرمول commission/totalValue و rounding برای هر نوع داخل scope مشخص است.
- [ ] request payload، types، enum semantics و فیلدهای شرطی/اختیاری مستند است.
- [ ] business response، رد قطعی، UNKNOWN، timeout و retry behavior روشن است.
- [ ] batch یا single-submit و اثرش روی صف/رگباری برنامه مشخص است.
- [ ] فایل‌های دقیق مجاز/ممنوع و wiring account-scoped تعیین شده‌اند.
- [ ] تست‌های fake/offline و معیار پذیرش هر مرحله نام‌گذاری شده‌اند.
- [ ] هیچ unknown ایمنی‌حیاتی با default یا حدس پوشانده نشده است.

## منابع موجود

- دانش جمع‌بندی: `../../../../دانش اتصال به مفید.md` (مسیر از ریشهٔ مخزن).
- نقشهٔ پیکربندی سفارش موجود: `mofid-order-configuration-roadmap.md`.
- شواهد: `authentication.md`, `account-and-balance.md`, `symbols-and-market.md`, `buying-selling-capacity.md`, `orders.md`, `api-catalog.md`, `network-discovery.md`, `unknowns-and-risks.md`.
- کد: `brokers/mofid/auth_adapter.py`, `brokers/mofid/instrument_provider.py`; این‌ها خودشان اثبات اتصال کامل Broker/ارسال نیستند.
- JavaScript: `../JavaScript/`; هر استنتاج باید نام فایل و محل/نشانهٔ قابل جست‌وجو داشته باشد.



# دليل إعداد SHAM3A AI PRODUCTION

## قبل أن تبدأ
- ارفع هذه النسخة إلى مستودعك `SHAM3A_AI`، ونسخة TEST إلى **مستودع منفصل**. لا تضعهما معاً.
- يُفضَّل أن يكون المستودع **عاماً (Public)**: دقائق GitHub Actions القياسية فيه مجانية. في المستودع الخاص الحصة محدودة (2000 دقيقة شهرياً في الخطة المجانية وقت إعداد هذا الدليل)، وانتظار موعد النشر يستهلك قرابة ساعة يومياً منها.
- شغّل نسخة TEST أولاً وشاهد الفيديوهات.

## رفع المشروع إلى GitHub
1. فك ضغط ملف ZIP. ارفع **محتويات** المجلد (وليس المجلد نفسه) إلى جذر المستودع: Add file ← Upload files ثم Commit.
2. المجلد `.github` والملف `.gitignore` يبدآن بنقطة وقد يخفيهما حاسوبك، فتأكد بعد الرفع من وجودهما.
3. إن لم يظهر `.github`: اختر Add file ← Create new file، واكتب مسار ملف الـ workflow كاملاً في خانة الاسم، ثم الصق محتواه كما هو. (أو استعمل GitHub Desktop.)

4. في المستودع: Settings ← Actions ← General ← Workflow permissions ← اختر Read and write permissions ثم Save.

## إعداد Google Cloud وYouTube (مرة واحدة)
1. افتح https://console.cloud.google.com وأنشئ مشروعاً جديداً.
2. APIs & Services ← Library ← ابحث عن YouTube Data API v3 ← Enable.
3. افتح Google Auth Platform (شاشة الموافقة OAuth consent screen): نوع الجمهور External، واملأ الاسم وبريد الدعم.
4. مهم جداً: في صفحة Audience اضغط **Publish app** لتصبح الحالة In production. إذا بقيت Testing ينتهي Refresh Token بعد 7 أيام.
5. Clients ← Create client ← النوع Web application، وفي Authorized redirect URIs أضف بالضبط: `https://developers.google.com/oauthplayground`
6. انسخ Client ID وClient secret.

## الحصول على Refresh Token (من المتصفح، دون أي برنامج)
1. افتح https://developers.google.com/oauthplayground
2. اضغط أيقونة الترس ← فعّل Use your own OAuth credentials ← الصق Client ID وClient secret.
3. في خانة Input your own scopes الصق العنوانين التاليين (بينهما مسافة) ثم Authorize APIs:

```
https://www.googleapis.com/auth/youtube.upload
https://www.googleapis.com/auth/youtube.readonly
```

4. اختر الحساب ثم **قناة شمعة** تحديداً. إن ظهر تحذير "Google hasn't verified this app" فاضغط Advanced ثم المتابعة (التطبيق تطبيقك أنت).
5. اضغط Exchange authorization code for tokens وانسخ Refresh token.

## إضافة الأسرار
المستودع ← Settings ← Secrets and variables ← Actions ← New repository secret. أضف ثلاثة بالأسماء نفسها:

| الاسم | القيمة |
|---|---|
| YOUTUBE_CLIENT_ID | من الخطوة 6 |
| YOUTUBE_CLIENT_SECRET | من الخطوة 6 |
| YOUTUBE_REFRESH_TOKEN | من Playground |

لا تضع هذه القيم في أي ملف ولا ترسلها لأحد.

## التفعيل والتشغيل
1. تبويب Actions ← فعّل الـ workflows إن طُلب.
2. SHAM3A Production ← Run workflow ← mode = **check**. هذا يفحص المفاتيح ولا يرفع شيئاً.
3. للنشر الفوري: mode = **run**. **تنبيه: ينشر فيديو علنياً حالاً.**
4. بعدها يعمل تلقائياً كل يوم: يبدأ 17:07، وينتظر، ثم يرفع الساعة 18:00 بتوقيت المغرب (GMT).
5. فعّل التحقق من القناة عبر https://www.youtube.com/verify حتى تُقبل الصورة المصغرة المخصصة. بدونه يُنشر الفيديو وتُسجَّل ملاحظة فقط.

## تشغيل نسخة الاختبار
1. ارفع محتويات SHAM3A_AI_TEST إلى مستودع منفصل. لا تضف إليه أي Secrets.
2. تبويب Actions ← SHAM3A Test ← Run workflow ← اختر القالب (all) والصيغة (short).
3. بعد انتهاء التشغيل نزّل Artifact باسم test-videos وشاهد الفيديوهات، واسمع صوت Edge-TTS فهو لم يُجرَّب بعد.

## النتائج والسجلات
Actions ← اختر التشغيل ← تظهر النتيجة في Summary، والملفات (الفيديو والصورة والسجل) في Artifacts لمدة 3 أيام. يرسل GitHub عادة بريداً عند الفشل، ويمكن ضبط ذلك من إعدادات Notifications في حسابك.

سجل الأفكار والنشر محفوظ في فرع `sham3a-state`. **لا تحذفه**، وإلا قد تتكرر الأسئلة.

## الأخطاء الشائعة
| الرسالة | الحل |
|---|---|
| Secrets ناقصة | أضف الاسم المذكور |
| invalid_grant | أنشئ Refresh Token جديداً وتأكد أن التطبيق In production |
| invalid_client | أعد نسخ Client ID وClient secret |
| quotaExceeded أو uploadLimitExceeded | انتظر يوماً |
| استُعمل الصوت البديل؛ النشر متوقف | تعذر Edge-TTS. تعيد المحاولة التشغيلات الاحتياطية 18:37 و20:43 |
| git push ... rejected | تشغيل آخر سبق. تأكد أيضاً من صلاحية Read and write |
| لا توجد أسئلة جديدة كافية | أضف أسئلة إلى data/challenges.json أو احذف knowledge من challenge_types (باقي القوالب تولّد محتواها) |

## حدود يجب أن تعرفها
- جدولة GitHub قد تتأخر أو تُسقط تشغيلاً، فموعد 18:00 ليس مضموناً بالدقيقة.
- قد يعطّل GitHub الجدولة في مستودع عام خامل 60 يوماً. إن توقف، أعد تفعيله من تبويب Actions.
- YouTube API: الحصة الافتراضية تكفي رفع فيديو يومياً بهامش واسع. منذ 2 نوفمبر 2026 لم تعد فيديوهات المشاريع غير الموثقة تُحبس على "خاص". تحقق مع ذلك من أن أول فيديو ظهر علنياً.
- سياسة YouTube لتحقيق الدخل قد ترفض المحتوى المتكرر المنتج بالجملة. نوّع الأسئلة وراجع القناة دورياً.
- بنك الأسئلة المحدود: 24 لغزاً و40 سؤال معلومات. الفيديو الطويل يستهلك 10 دفعة واحدة. عند نفادها ينتقل النظام إلى الأنواع المولّدة تلقائياً.

## الإعدادات (`config/settings.json`)
يمكن تغييرها من موقع GitHub مباشرة (أيقونة القلم). كل ما يلي اختياري.

| المفتاح | المعنى |
|---|---|
| video_type | auto أو short أو long |
| long_every_n_days | في وضع auto: فيديو طويل كل N يوماً (0 = قصير دائماً) |
| challenge_types | القوالب المفعّلة: riddles, knowledge, challenges, observation, memory |
| intro.duration_seconds / style | مدة المقدمة (5 إلى 10) وأسلوبها (auto أو اسم أسلوب) |
| min_quality_score | أقل درجة تسمح بالنشر (80) |
| short / long .questions | عدد الأسئلة، وهو ما يحدد المدة وعدد المشاهد |
| think_seconds | مدة العد التنازلي |
| width / height / export | الأبعاد والجودة |
| voice.name / rate / pitch | الصوت (مثل ar-MA-JamalNeural أو ar-EG-SalmaNeural) وسرعته ونبرته |
| allow_offline_voice_publish | السماح بالنشر بالصوت البديل (false افتراضياً) |
| audio | مستويات الموسيقى والمؤثرات |
| schedule.publish_time | وقت النشر بتوقيت المغرب (إن غيّرته يلزم تغيير أوقات cron أيضاً) |
| youtube.made_for_kids | هل المحتوى موجّه للأطفال (اختر بصدق) |

المدد المقاسة: القصير بين 34 و46 ثانية مع المقدمة (بالصوت البديل). الطويل بخمسة أسئلة 110 ثوانٍ، وبعشرة لم يُقَس.
لغة المحتوى وأسلوب الهوية العربية ثابتان في الكود. لا يوجد خيار لغة أخرى.

## مفتاح Gemini (للأسئلة المتنوعة)
1. افتح https://aistudio.google.com/apikey وأنشئ مفتاحاً في مشروع **بدون فوترة** حتى لا تُحاسَب أبداً.
2. في كل مستودع: Settings ← Secrets and variables ← Actions ← New repository secret، بالاسم `GEMINI_API_KEY`.
3. لا ترسل المفتاح لأحد. بدونه، أو عند نفاد الحصة، يستعمل النظام بنك الأسئلة المحلي.

الخيارات تظهر فقط للمستوى 4 و5 (`options_from_level` في الإعدادات). أسئلة البنك المحلي بلا مستوى، فتظهر بلا خيارات.

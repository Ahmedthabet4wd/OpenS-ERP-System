# دليل تثبيت ERPNext Arabic Edition على Windows

## معلومات الإصدار

| البند | التفاصيل |
|-------|----------|
| النظام | ERPNext Arabic Edition — النسخة العربية المترجمة كاملة (99.99%) |
| المطور | **taha deab** |
| المستودع | [github.com/tahadeab/erpnext_Arabic](https://github.com/tahadeab/erpnext_Arabic) |
| بيئة التشغيل على Windows | Docker Desktop مع WSL2 |
| رابط الواجهة بعد التثبيت | http://localhost:8080 |
| المستخدم الافتراضي | Administrator |
| كلمة المرور الافتراضية | admin |

## لماذا Docker وليس تثبيتاً مباشراً؟

نظام ERPNext مبني على بيئة Frappe Framework التي تعمل أساساً على لينكس (Python + Node.js + MariaDB + Redis)، ولا يوجد دعم رسمي لتثبيته مباشرة على Windows. لذلك فإن الطريقة المعتمدة عالمياً لتشغيله على Windows هي **Docker Desktop مع WSL2**، وهي الطريقة الرسمية الموثقة من فريق Frappe نفسه. هذا المثبّت ي自動化 كل هذه الخطوات نيابةً عنك.

## متطلبات النظام

| المطلب | الحد الأدنى |
|--------|-------------|
| نظام التشغيل | Windows 10/11 (نسخة 64-bit، Pro أو Home محدثة) |
| الذاكرة | 8 GB RAM (16 GB مستحسن) |
| المساحة | 20 GB قرص فارغ |
| الاتصال بالإنترنت | مطلوب أثناء التثبيت (تنزيل Docker وصورة النظام) |

## طريقة التثبيت — ثلاث طرق

### الطريقة الأولى: المثبّت EXE (الأسهل)

1. حمّل ملف `ERPNext_Arabic_Edition_Setup.exe` من صفحة Releases في المستودع
2. شغّله بضغط كليك يمين ثم **"Run as Administrator"**
3. اتبع خطوات المعالج — سيقوم تلقائياً بـ:
   - تثبيت WSL2 (بيئة لينكس داخل Windows)
   - تنزيل وتثبيت Docker Desktop
   - بناء صورة النظام من الكود العربي (30–90 دقيقة)
   - تشغيل النظام وفتح المتصفح
4. عند ظهور رسالة "اكتمل التثبيت بنجاح"، افتح الرابط: **http://localhost:8080**

### الطريقة الثانية: التثبيت اليدوي بالسكربت

إن لم ترغب باستخدام المثبّت EXE، أو إذا أردت التثبيت من ملفات المشروع مباشرة:

1. افتح PowerShell **كمسؤول** (Run as Administrator)
2. انتقل إلى مجلد المشروع ثم شغّل:

```powershell
cd C:\مسار\المشروع\installer\scripts
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

### الطريقة الثالثة: Docker يدوياً خطوة بخطوة

للمستخدمين المتقدمين:

```powershell
# 1. تثبيت WSL2
wsl --install --no-launch
wsl --update

# 2. تنزيل وتثبيت Docker Desktop من:
#    https://www.docker.com/products/docker-desktop/

# 3. تشغيل Docker Desktop والانتظار حتى يصبح جاهزاً

# 4. بناء صورة النسخة العربية
cd C:\مسار\المشروع\installer\docker
docker build -t erpnext-arabic:latest .

# 5. تشغيل النظام
docker compose up -d

# 6. انتظر 5 دقائق ثم افتح http://localhost:8080
```

## التشغيل والإيقاف بعد التثبيت

بعد اكتمال التثبيت، يمكنك في أي وقت:

| الإجراء | الأمر |
|---------|-------|
| تشغيل النظام | افتح اختصار سطح المكتب "ERPNext Arabic Edition" أو شغّل `start.bat` |
| إيقاف النظام | شغّل `stop.bat` |
| فتح الواجهة | http://localhost:8080 |
| عرض السجلات | `docker compose logs -f` (من مجلد docker) |

## تغيير كلمة المرور

بعد تسجيل الدخول لأول مرة، يُنصح بتغيير كلمة مرور مسؤول النظام:

```powershell
cd C:\ProgramFiles\ERPNextArabic\docker
docker compose exec backend bench --site frontend set-admin-password "كلمة-مرور-الجديدة"
```

## حل المشاكل الشائعة

| المشكلة | الحل |
|---------|------|
| "Docker Desktop is not running" | أعد تشغيل Docker Desktop من قائمة Start وانتظر دقيقة |
| المنفذ 8080 محجوز | تأكد من إغلاق أي برنامج يستخدم 8080، أو عدّل المنفذ في compose.yml |
| البناء يستغرق وقتاً طويلاً | أمر طبيعي — بناء الصورة أول مرة يستغرق 30–90 دقيقة |
| النظام بطيء | زد الذاكرة المخصصة لـ WSL2 في ملف .wslconfig إلى 8GB |
| فشل بناء الصورة | تأكد من اتصال الإنترنت وأعد تشغيل Docker |

## تم اختبار هذا التثبيت

تم اختبار مسار التثبيت كاملاً (بناء الصورة، تشغيل جميع الخدمات، وتحميل الواجهات) على بيئة Docker، وتأكدنا من عمل النظام بنجاح: صفحة الدخول تعمل على http://localhost:8080، وتُحمَّل أكثر من 5,700 سلسلة ترجمة عربية فعلياً داخل النظام.

## الأمان

هذا التثبيت للاستخدام المحلي والتطوير. إذا أردت نشر النظام لعدة مستخدمين أو إنتاج فعلي، استخدم طريقة الإنتاج الرسمية بـ Traefik/SSL الموثقة في مستودع frappe_docker.

## الرخصة

هذا النظام مرخّص تحت **GNU General Public License v3** كما المشروع الأصلي ERPNext. حقوق النشر الأصلية محفوظة لـ Frappe Technologies Pvt. Ltd.

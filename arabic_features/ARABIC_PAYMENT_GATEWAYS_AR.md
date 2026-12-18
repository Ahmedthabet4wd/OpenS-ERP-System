# بوابات الدفع المحلية للسوق العربي

**المطور: taha deab — ERPNext Arabic Edition**

## نظرة عامة

تقدم النسخة العربية من ERPNext إطار عمل جاهزاً لربط بوابات الدفع المحلية في السوق العربي، مبنياً على بنية تطبيق `frappe/payments` الرسمي. الغرض من هذا الإطار هو تسريع تكامل بوابات الدفع الإقليمية التي لا يدعمها ERPNext الأصلي (والذي يركز على Razorpay و Stripe و PayPal).

## البوابات المدعومة

| البوابة | الدولة | وسائل الدفع | الحالة |
|---------|--------|-------------|--------|
| **ميسر (Moyasar)** | السعودية والخليج | mada (مدى)، Apple Pay، STC Pay، SADAD (سداد)، Visa/Mastercard | إطار جاهز — يتطلب تفعيل مفاتيح حسابك |
| **تاب (Tap Payments)** | الكويت والخليج ومصر | KNET، mada، بطاقات الخليج، Apple Pay | إطار جاهز — يتطلب تفعيل مفاتيح حسابك |

> **ملاحظة مهمة**: تم بناء التكاملات وفق التوثيق الرسمي العام للبوابتين. قبل الاستخدام الإنتاجي يجب: التسجيل في البوابة، الحصول على مفاتيح sandbox، اختبار التدفق كاملاً، ثم الترقية إلى مفاتيح الإنتاج.

## العملات العربية المدعومة

| العملة | الدولة | الكسور العشرية |
|--------|--------|----------------|
| SAR — ريال سعودي | السعودية | 2 |
| AED — درهم إماراتي | الإمارات | 2 |
| KWD — دينار كويتي | الكويت | 3 |
| BHD — دينار بحريني | البحرين | 3 |
| QAR — ريال قطري | قطر | 2 |
| OMR — ريال عماني | عمان | 3 |
| EGP — جنيه مصري | مصر | 2 |
| JOD — دينار أردني | الأردن | 3 |

## هيكل الكود

```
erpnext/arabic_utils/payment_gateways/
├── __init__.py              # ترويسة الوحدة
├── base_gateway.py          # الفئة الأساسية المشتركة (توقيع webhook، تحقق العملات، معالجة الردود)
├── moyasar.py               # بوابة ميسر (السعودية)
├── tap_payments.py          # بوابة تاب (الكويت/الخليج)
└── api.py                   # واجهات API معلَّمة كـ whitelisted للاستخدام من Web Forms
```

## الاستخدام من Web Form

في سكربت العميل لأي Web Form:

```javascript
// إنشاء دفعة ميسر بـ mada أو بطاقة
frappe.call({
    method: "erpnext.arabic_utils.payment_gateways.api.create_moyasar_charge",
    args: {
        amount: 150,
        currency: "SAR",
        description: "فاتورة رقم 1001",
        return_url: "https://mysite.com/thank-you",
        method: "creditcard"   // أو: applepay, stcpay, sadad
    },
    callback: function(r) {
        if (r.message && r.message.payment_url) {
            window.location.href = r.message.payment_url;
        }
    }
});
```

## خطوات التفعيل (للمسؤول)

**1. التسجيل في البوابة**: أنشئ حساباً تجارياً في [moyasar.com](https://moyasar.com) أو [tap.company](https://tap.company) واحصل على مفاتيح sandbox ثم الإنتاج.

**2. حفظ الإعدادات**: أضف مفاتيح البوابة إلى `site_config.json`:

```json
{
  "arabic_payment_gateways": {
    "moyasar": {
      "api_key": "sk_live_...",
      "secret_key": "...",
      "is_sandbox": false
    },
    "tap": {
      "api_key": "...",
      "secret_key": "sk_...",
      "is_sandbox": false
    }
  }
}
```

**3. الاستخدام**: الاستدعاء يتم عبر واجهات `api.py` من Web Forms أو Payment Requests كما في المثال أعلاه.

**4. التحقق من الدفع**: بعد عودة العميل من صفحة البوابة، استدعِ `check_moyasar_charge` أو `check_tap_charge` للتحقق من الحالة وتحديث سند القبض.

## إضافة بوابة جديدة (دليل المطور)

لإضافة بوابة أخرى (مثل PayTabs أو HyperPay أو Fawry):

1. أنشئ ملفاً جديداً في المجلد يرث من `BaseArabicGateway`.
2. حدد `BASE_URL` و `SANDBOX_URL` و `GATEWAY_NAME`.
3. نفّذ `create_payment` و `check_payment_status` و `on_payment_callback` وفق توثيق البوابة.
4. أضفها إلى قاموس `GATEWAYS` في `api.py` وأنشئ دوالها whitelisted.

توفر الفئة الأساسية بالفعل: التحقق من العملات العربية، التحقق من توقيعات HMAC، وبنية معالجة الأخطاء.

## التوافق مع رخصة GPL v3

جميع الملفات الجديدة مرخصة تحت GPL v3 مثل بقية المشروع، وتعتمد على مكتبات مفتوحة المصدر متوافقة (requests — MIT). لم يتم تضمين أي مكتبات مغلقة أو SDKs خاصة بالبوابات.

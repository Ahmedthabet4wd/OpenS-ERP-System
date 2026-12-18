# Copyright (c) 2026, taha deab (ERPNext Arabic Edition)
# رخصة GNU العمومية العامة الإصدار الثالث (GPL v3)
# بوابة ميسر (Moyasar) — السعودية والخليج
# تدعم: mada، Apple Pay، STC Pay، SADAD، Visa/Mastercard
# التوثيق الرسمي: https://docs.moyasar.com

"""تكامل بوابة ميسر (Moyasar) مع ERPNext.

ميسر هي بوابة دفع سعودية تدعم وسائل الدفع المحلية الأشهر:
mada (مدى)، Apple Pay، STC Pay، SADAD (سداد)، وبطاقات Visa/Mastercard.

للاستخدام:
1. سجّل حساباً تجارياً في https://moyasar.com واحصل على المفاتيح.
2. احفظ الإعدادات في ERPNext عبر إعدادات البوابة (Payment Gateway).
3. عند إنشاء طلب دفع على Web Form أو Payment Request، اختر Moyasar كطريقة.

ملاحظة مهمة: هذا التكامل مبني على التوثيق الرسمي العام لـ Moyasar API.
قبل الاستخدام الإنتاجي، يجب اختبار sandbox والتأكد من توافق الإصدارات،
واستكمال معاملات API الخاصة بحسابك التجاري.
"""

from .base_gateway import BaseArabicGateway


class MoyasarGateway(BaseArabicGateway):
	"""بوابة ميسر — السعودية والخليج."""

	GATEWAY_NAME = "Moyasar"
	BASE_URL = "https://api.moyasar.com"
	SANDBOX_URL = "https://api.moyasar.com/v1"  # sandbox عبر نفس النطاق مع مفاتيح تجريبية

	# وسائل الدفع المدعومة
	SUPPORTED_METHODS = ["creditcard", "applepay", "stcpay", "sadad"]

	def _headers(self):
		headers = super()._headers()
		# Moyasar يستخدم Basic Auth: api_key كأسم المستخدم وكلمة المرور
		import base64

		credentials = base64.b64encode(("%s:%s" % (self.api_key, self.api_key)).encode()).decode()
		headers["Authorization"] = "Basic %s" % credentials
		return headers

	def create_payment(self, amount, currency, description, callback_url, return_url, method="creditcard"):
		"""إنشاء طلب دفع عبر Moyasar.

		Args:
			method: وسيلة الدفع — creditcard | applepay | stcpay | sadad
		"""
		self.validate_arab_currency(currency, amount)
		if method not in self.SUPPORTED_METHODS:
			raise ValueError("وسيلة الدفع %s غير مدعومة. المدعومة: %s" % (method, ", ".join(self.SUPPORTED_METHODS)))

		payload = {
			"amount": int(float(amount) * 100),  # Moyasar يقبل الهللات (هللة)
			"currency": currency,
			"description": description,
			"callback_url": callback_url,
			"return_url": return_url,
			method: {},
		}

		data = self._request("POST", "v1/payments", data=payload)

		return {
			"payment_url": data.get("redirect_url", ""),
			"gateway_reference": data.get("id", ""),
			"status": data.get("status", ""),
			"source": data.get("source"),
		}

	def check_payment_status(self, gateway_reference):
		"""الاستعلام عن حالة دفعة Moyasar."""
		data = self._request("GET", "v1/payments/%s" % gateway_reference)
		return {
			"gateway_reference": data.get("id", ""),
			"status": data.get("status", ""),
			"amount": (data.get("amount", 0) or 0) / 100.0,
			"source": data.get("source"),
			"fee": (data.get("fee", 0) or 0) / 100.0,
		}

	def on_payment_callback(self, payload):
		"""معالجة رد Moyasar بعد الدفع.

		Moyasar يرسل البيانات كنموذج URL-encoded أو JSON.
		الحالة النهائية الناجحة: status == 'paid'.
		"""
		if isinstance(payload, str):
			from urllib.parse import parse_qs

			payload = {k: v[0] for k, v in parse_qs(payload).items()}

		status = payload.get("status", "")
		if status == "paid":
			return {
				"gateway_reference": payload.get("id", ""),
				"status": "paid",
				"amount": float(payload.get("amount", 0)) / 100.0,
				"fee": float(payload.get("fee", 0)) / 100.0,
				"source": payload.get("source_type", ""),
			}
		return {
			"gateway_reference": payload.get("id", ""),
			"status": status or "failed",
			"amount": 0,
			"source": "",
		}

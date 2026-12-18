# Copyright (c) 2026, taha deab (ERPNext Arabic Edition)
# رخصة GNU العمومية العامة الإصدار الثالث (GPL v3)
# بوابة تاب (Tap Payments) — الكويت ودول الخليج
# التوثيق الرسمي: https://developers.tap.company

"""تكامل بوابة تاب (Tap Payments) مع ERPNext.

تاب هي بوابة دفع كويتية تخدم دول الخليج ومصر، وتدعم البطاقات المحلية
(KNET للكويت، Mada للسعودية، بطاقات الإمارات...) وApple Pay.

ملاحظة مهمة: هذا التكامل مبني على التوثيق الرسمي العام لـ Tap API v2.
قبل الاستخدام الإنتاجي، يجب اختبار sandbox واستكمال معاملات حسابك التجاري.
"""

from .base_gateway import BaseArabicGateway


class TapGateway(BaseArabicGateway):
	"""بوابة تاب (Tap Payments) — الكويت والخليج."""

	GATEWAY_NAME = "Tap"
	BASE_URL = "https://api.tap.company/v2"
	SANDBOX_URL = "https://sandbox.tap.company/v2"

	def _headers(self):
		headers = super()._headers()
		headers["Authorization"] = "Bearer %s" % self.secret_key or self.api_key
		return headers

	def create_payment(self, amount, currency, description, callback_url, return_url, method="KNET"):
		"""إنشاء طلب دفع عبر Tap."""
		self.validate_arab_currency(currency, amount)

		payload = {
			"amount": float(amount),
			"currency": currency,
			"threeDSecure": True,
			"save_card": False,
			"description": description,
			"statement_descriptor": "ERPNext",
			"metadata": {"udf1": "ERPNext Arabic Edition"},
			"reference": {
				"transaction": "ERP-%s" % description[:20],
				"order": "ORDER-%s" % description[:20],
			},
			"receipt": {"email": True, "sms": False},
			"customer": {"first_name": "Customer", "last_name": "", "email": ""},
			"source": {"id": "src_%s" % method.lower()},
			"redirect": {"url": return_url},
			"post": {"url": callback_url},
		}

		data = self._request("POST", "charges", data=payload)

		return {
			"payment_url": data.get("transaction", {}).get("url", ""),
			"gateway_reference": data.get("id", ""),
			"status": data.get("status", ""),
		}

	def check_payment_status(self, gateway_reference):
		data = self._request("GET", "charges/%s" % gateway_reference)
		return {
			"gateway_reference": data.get("id", ""),
			"status": data.get("status", ""),
			"amount": data.get("amount", 0),
		}

	def on_payment_callback(self, payload):
		"""معالجة رد Tap بعد الدفع — الحالة الناجحة: CAPTURED."""
		status = payload.get("status", "").upper()
		if status == "CAPTURED":
			return {
				"gateway_reference": payload.get("id", ""),
				"status": "paid",
				"amount": float(payload.get("amount", 0)),
				"source": payload.get("source", {}).get("payment_type", ""),
			}
		return {
			"gateway_reference": payload.get("id", ""),
			"status": "failed",
			"amount": 0,
			"source": "",
		}

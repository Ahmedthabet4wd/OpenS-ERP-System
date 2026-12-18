# Copyright (c) 2026, taha deab (ERPNext Arabic Edition)
# رخصة GNU العمومية العامة الإصدار الثالث (GPL v3)
# الفئة الأساسية المشتركة لبوابات الدفع العربية
#
# توفر هذه الفئة الأدوات المشتركة: بناء طلبات الدفع، التحقق من التوقيعات،
# معالجة ردود الاتصال (webhooks)، وتحديث حالة الدفع في ERPNext.

"""الفئة الأساسية لبوابات الدفع المحلية.

كل بوابة محلية (ميسر Moyasar، تاب Tap، PayTabs...) ترث من هذه الفئة
وتحدد فقط نقاط النهاية (endpoints) الخاصة بها وتفاصيل ترميز المفاتيح.
"""

import hashlib
import hmac
import json
import logging
from urllib.parse import urlencode

import requests

logger = logging.getLogger(__name__)

# عملات السوق العربي المدعومة في التحقق
ARAB_CURRENCIES = {
	"SAR": {"name": "ريال سعودي", "decimal": 2},
	"AED": {"name": "درهم إماراتي", "decimal": 2},
	"KWD": {"name": "دينار كويتي", "decimal": 3},
	"BHD": {"name": "دينار بحريني", "decimal": 3},
	"QAR": {"name": "ريال قطري", "decimal": 2},
	"OMR": {"name": "ريال عماني", "decimal": 3},
	"EGP": {"name": "جنيه مصري", "decimal": 2},
	"JOD": {"name": "دينار أردني", "decimal": 3},
}


class BaseArabicGateway:
	"""فئة أساسية لبوابات الدفع المحلية — تُرث من قبل كل بوابة."""

	# يجب أن تحدد كل بوابة مشتقة هذه الخصائص
	GATEWAY_NAME = ""
	BASE_URL = ""
	SANDBOX_URL = ""

	def __init__(self, settings):
		"""
		Args:
			settings (dict): إعدادات البوابة — المفاتيح:
				api_key, secret_key, is_sandbox (اختياري، افتراضي False)
		"""
		self.api_key = settings.get("api_key", "")
		self.secret_key = settings.get("secret_key", "")
		self.is_sandbox = bool(settings.get("is_sandbox", False))
		if not self.api_key:
			raise ValueError("يجب توفير api_key في إعدادات البوابة")

	@property
	def base_url(self):
		return self.SANDBOX_URL if self.is_sandbox else self.BASE_URL

	def _headers(self):
		"""الترويسات الافتراضية — تُعدَّل في الفئات المشتقة."""
		return {
			"Content-Type": "application/json",
			"Accept": "application/json",
		}

	def _request(self, method, endpoint, data=None, params=None):
		"""إرسال طلب HTTP موثق إلى البوابة مع معالجة الأخطاء."""
		url = self.base_url.rstrip("/") + "/" + endpoint.lstrip("/")
		headers = self._headers()
		try:
			resp = requests.request(
				method,
				url,
				json=data,
				params=params,
				headers=headers,
				timeout=30,
			)
			resp.raise_for_status()
			return resp.json()
		except requests.exceptions.RequestException as e:
			logger.error("خطأ في الاتصال ببوابة %s: %s", self.GATEWAY_NAME, e)
			raise

	def create_payment(self, amount, currency, description, callback_url, return_url):
		"""إنشاء طلب دفع جديد — يجب تنفيذه في الفئات المشتقة.

		Args:
			amount: المبلغ (رقم)
			currency: رمز العملة (مثل SAR)
			description: وصف العملية
			callback_url: رابط إشعار البوابة عن النتيجة (webhook)
			return_url: رابط إعادة العميل بعد الدفع

		Returns:
			dict: {payment_url, gateway_reference, status}
		"""
		raise NotImplementedError("يجب تنفيذ create_payment في الفئة المشتقة")

	def verify_webhook_signature(self, payload, signature):
		"""التحقق من توقيع إشعار البوابة — يُعدَّل في الفئات المشتقة.

		المعيار الشائع: HMAC-SHA256 للحمولة باستخدام secret_key.
		"""
		expected = hmac.new(
			self.secret_key.encode("utf-8"),
			payload if isinstance(payload, bytes) else payload.encode("utf-8"),
			hashlib.sha256,
		).hexdigest()
		return hmac.compare_digest(expected, signature)

	def check_payment_status(self, gateway_reference):
		"""الاستعلام عن حالة الدفع — يُعدَّل في الفئات المشتقة."""
		raise NotImplementedError("يجب تنفيذ check_payment_status في الفئة المشتقة")

	@staticmethod
	def validate_arab_currency(currency, amount):
		"""التحقق من صحة العملة العربية والمبلغ."""
		if currency not in ARAB_CURRENCIES:
			raise ValueError("العملة %s غير مدعومة. العملات المدعومة: %s" % (currency, ", ".join(ARAB_CURRENCIES)))
		amount = float(amount)
		if amount <= 0:
			raise ValueError("المبلغ يجب أن يكون أكبر من صفر")
		return amount

	def on_payment_callback(self, payload):
		"""معالجة رد البوابة وتحديث سند القبض في ERPNext.

		يُستدعى هذا الأسلوب من Web Form / Payment Request عند عودة العميل
		أو عند وصول إشعار webhook. النتيجة dict يحتوي الحالة المرجعية.
		"""
		raise NotImplementedError("يجب تنفيذ on_payment_callback في الفئة المشتقة")

# Copyright (c) 2026, taha deab (ERPNext Arabic Edition)
# رخصة GNU العمومية العامة الإصدار الثالث (GPL v3)
# واجهات API لبوابات الدفع العربية — قابلة للاستدعاء من Web Forms
#
# الاستخدام من Web Form / سكربت العميل:
#   frappe.call({
#       method: "erpnext.arabic_utils.payment_gateways.api.create_moyasar_charge",
#       args: { amount: 150, currency: "SAR", description: "فاتورة رقم 1001",
#               return_url: "https://mysite.com/thank-you" },
#       callback: function(r) { window.location = r.message.payment_url; }
#   });

"""واجهات برمجية (APIs) لبوابات الدفع العربية.

كل الدوال في هذا الملف مُعلَّمة كـ whitelisted لتكون قابلة للاستدعاء
من Web Forms وسكربتات العميل في ERPNext.
"""

GATEWAYS = {
	"moyasar": "erpnext.arabic_utils.payment_gateways.moyasar.MoyasarGateway",
	"tap": "erpnext.arabic_utils.payment_gateways.tap_payments.TapGateway",
}


def _get_gateway_class(gateway_key):
	"""استرجاع فئة البوابة من اسمها."""
	if gateway_key not in GATEWAYS:
		raise ValueError("البوابة %s غير معروفة. المعروفة: %s" % (gateway_key, ", ".join(GATEWAYS)))
	module_path, class_name = GATEWAYS[gateway_key].rsplit(".", 1)
	import importlib

	module = importlib.import_module(module_path)
	return getattr(module, class_name)


def _get_gateway_settings(gateway_key):
	"""قراءة إعدادات البوابة من إعدادات ERPNext (DocType Settings).

	التخزين المقترح: إنشاء DocType مخصص أو استخدام إعدادات التطبيق
	`Payment Gateway` من frappe/payments وحفظ المفاتيح في الحقول:
	api_key و secret_key و is_sandbox.
	"""
	try:
		import frappe

		settings = frappe.db.get_value(
			"Arabic Payment Gateway Settings",
			{"gateway": gateway_key},
			["api_key", "secret_key", "is_sandbox"],
			as_dict=True,
		)
		if not settings:
			# fallback: إعدادات عامة في Site Config
			settings = frappe.conf.get("arabic_payment_gateways", {}).get(gateway_key, {})
		return settings or {}
	except Exception:
		return {}


def _whitelisted(fn):
	try:
		import frappe

		return frappe.whitelist(allow_guest=True)(fn)
	except ImportError:
		return fn


@_whitelisted
def create_moyasar_charge(amount, currency, description, return_url, method="creditcard"):
	"""إنشاء دفعة ميسر (mada / Apple Pay / STC Pay / SADAD)."""
	settings = _get_gateway_settings("moyasar")
	gateway = _get_gateway_class("moyasar")(settings)
	callback_url = return_url  # في الإنتاج: استخدم رابط webhook مخصص
	return gateway.create_payment(amount, currency, description, callback_url, return_url, method)


@_whitelisted
def check_moyasar_charge(gateway_reference):
	"""الاستعلام عن حالة دفعة ميسر."""
	settings = _get_gateway_settings("moyasar")
	gateway = _get_gateway_class("moyasar")(settings)
	return gateway.check_payment_status(gateway_reference)


@_whitelisted
def create_tap_charge(amount, currency, description, return_url, method="KNET"):
	"""إنشاء دفعة تاب (KNET الكويت / mada السعودية / بطاقات الخليج)."""
	settings = _get_gateway_settings("tap")
	gateway = _get_gateway_class("tap")(settings)
	callback_url = return_url
	return gateway.create_payment(amount, currency, description, callback_url, return_url, method)


@_whitelisted
def check_tap_charge(gateway_reference):
	"""الاستعلام عن حالة دفعة تاب."""
	settings = _get_gateway_settings("tap")
	gateway = _get_gateway_class("tap")(settings)
	return gateway.check_payment_status(gateway_reference)

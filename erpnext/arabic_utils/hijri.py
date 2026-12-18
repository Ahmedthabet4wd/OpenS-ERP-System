# Copyright (c) 2026, taha deab (ERPNext Arabic Edition)
# رخصة GNU العمومية العامة الإصدار الثالث (GPL v3)
# وحدة دعم التقويم الهجري — التقويم الرسمي أم القرى (السعودية)
#
# تعتمد على مكتبة hijridate مفتوحة المصدر (رخصة Apache-2.0)
# تُثبَّت تلقائياً عبر requirements.txt عند بناء الصورة

"""
أدوات التقويم الهجري للنسخة العربية من ERPNext.

يوفر هذا الملف دوال التحويل بين التاريخ الميلادي والتاريخ الهجري
وفق تقويم أم القرى الرسمي المستخدم في المملكة العربية السعودية
ومعظم دول الخليج العربي.

أمثلة:
    >>> from erpnext.arabic_utils.hijri import gregorian_to_hijri
    >>> gregorian_to_hijri("2026-08-14")
    '1448-03-01'

    >>> from erpnext.arabic_utils.hijri import hijri_to_gregorian
    >>> hijri_to_gregorian("1448-03-01")
    '2026-08-14'

    >>> from erpnext.arabic_utils.hijri import format_hijri_ar
    >>> format_hijri_ar("1448-03-01")
    '1 محرم 1448هـ'
"""

from datetime import date

# أسماء الأشهر الهجرية بالعربية
HIJRI_MONTHS_AR = [
    "",
    "محرم",
    "صفر",
    "ربيع الأول",
    "ربيع الثاني",
    "جمادى الأولى",
    "جمادى الآخرة",
    "رجب",
    "شعبان",
    "رمضان",
    "شوال",
    "ذو القعدة",
    "ذو الحجة",
]

# أسماء الأشهر الهجرية بالإنجليزية (كما تنطق)
HIJRI_MONTHS_EN = [
    "",
    "Muharram",
    "Safar",
    "Rabi' al-Awwal",
    "Rabi' al-Thani",
    "Jumada al-Ula",
    "Jumada al-Thani",
    "Rajab",
    "Sha'ban",
    "Ramadan",
    "Shawwal",
    "Dhu al-Qi'dah",
    "Dhu al-Hijjah",
]


def _to_hijri(year, month, day):
    """تحويل تاريخ ميلادي إلى كائن تاريخ هجري (أم القرى)."""
    from hijridate import Gregorian  # Apache-2.0

    return Gregorian(year, month, day).to_hijri()


def _to_gregorian(year, month, day):
    """تحويل تاريخ هجري إلى كائن تاريخ ميلادي."""
    from hijridate import Hijri  # Apache-2.0

    return Hijri(year, month, day).to_gregorian()


def _parse_date_str(date_str):
    """تحليل سلسلة تاريخ بصيغة YYYY-MM-DD إلى (سنة، شهر، يوم)."""
    parts = str(date_str).strip().split("-")
    if len(parts) != 3:
        raise ValueError("صيغة التاريخ غير صحيحة، يجب أن تكون YYYY-MM-DD: %s" % date_str)
    try:
        return int(parts[0]), int(parts[1]), int(parts[2])
    except ValueError:
        raise ValueError("صيغة التاريخ غير صحيحة: %s" % date_str)


def gregorian_to_hijri(date_str):
    """تحويل تاريخ ميلادي إلى هجري بصيغة 'YYYY-MM-DD'.

    Args:
        date_str: تاريخ ميلادي بصيغة YYYY-MM-DD أو كائن date.

    Returns:
        سلسلة نصية بالتاريخ الهجري بصيغة YYYY-MM-DD.
    """
    if isinstance(date_str, date):
        y, m, d = date_str.year, date_str.month, date_str.day
    else:
        y, m, d = _parse_date_str(date_str)
    h = _to_hijri(y, m, d)
    return "%04d-%02d-%02d" % (h.year, h.month, h.day)


def hijri_to_gregorian(date_str):
    """تحويل تاريخ هجري إلى ميلادي بصيغة 'YYYY-MM-DD'.

    Args:
        date_str: تاريخ هجري بصيغة YYYY-MM-DD.

    Returns:
        سلسلة نصية بالتاريخ الميلادي بصيغة YYYY-MM-DD.
    """
    y, m, d = _parse_date_str(date_str)
    g = _to_gregorian(y, m, d)
    return "%04d-%02d-%02d" % (g.year, g.month, g.day)


def format_hijri_ar(date_str, lang="ar"):
    """تحويل تاريخ ميلادي إلى نص هجري مقروء بالعربية.

    Args:
        date_str: تاريخ ميلادي بصيغة YYYY-MM-DD.
        lang: 'ar' للنص العربي أو 'en' للإنجليزية.

    Returns:
        نص مثل: '1 محرم 1448هـ'
    """
    y, m, d = _parse_date_str(date_str)
    h = _to_hijri(y, m, d)
    months = HIJRI_MONTHS_AR if lang == "ar" else HIJRI_MONTHS_EN
    suffix = "هـ" if lang == "ar" else "AH"
    return "%d %s %d%s" % (h.day, months[h.month], h.year, suffix)


def get_today_hijri(lang="ar"):
    """التاريخ الهجري لليوم."""
    today = date.today()
    return format_hijri_ar("%d-%02d-%02d" % (today.year, today.month, today.day), lang)


# ----- وظائف مخصصة لـ Frappe (تُستخدم كـ Doc events و Whitelisted APIs) -----

def frappe_whitelisted(fn):
    """مُعدِّل يجعل الدالة callable عبر فریم وورك Frappe عند توفره."""
    try:
        import frappe

        return frappe.whitelist()(fn)
    except ImportError:
        return fn


@frappe_whitelisted
def api_gregorian_to_hijri(date_str):
    """واجهة API لتحويل التاريخ الميلادي إلى هجري."""
    return {"hijri_date": gregorian_to_hijri(date_str), "hijri_text": format_hijri_ar(date_str)}


@frappe_whitelisted
def api_hijri_to_gregorian(date_str):
    """واجهة API لتحويل التاريخ الهجري إلى ميلادي."""
    return {"gregorian_date": hijri_to_gregorian(date_str)}

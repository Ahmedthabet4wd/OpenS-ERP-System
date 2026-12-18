# Copyright (c) 2026, taha deab (ERPNext Arabic Edition)
# رخصة GNU العمومية العامة الإصدار الثالث (GPL v3)
# سكربت إضافة حقول التاريخ الهجري إلى النماذج الرئيسية
#
# الاستخدام (من مجلد frappe-bench):
#   bench --site كل-المواقع execute erpnext.arabic_utils.setup_hijri_fields.setup
#   bench --site كل-المواقع migrate
#
# يضيف سكربت العميل hijri_date_display.js تلقائياً لعرض التاريخ الهجري
# أسفل التاريخ الميلادي في النماذج.

"""إعداد حقول التاريخ الهجري للنسخة العربية.

هذا السكربت يقوم بإضافة حقل بيانات مقروءة (Read Only) باسم
`hijri_date_display` إلى النماذج الرئيسية التي تحتوي على تاريخ رئيسي،
بحيث يعرض التاريخ الهجري المقابل بشكل تلقائي.

يتم تثبيت سكربت العميل المرتبط (`hijri_date_display.js`) عبر إعداد
`app_include_js` في hooks.py، ولا يحتاج السكربت إلى أي تعديل على
قوالب النماذج الأساسية.
"""

HIJRI_DOCTYPES = [
    ("Sales Invoice", "posting_date", "تاريخ الفاتورة الهجري"),
    ("Purchase Invoice", "posting_date", "تاريخ الفاتورة الهجري"),
    ("Sales Order", "transaction_date", "تاريخ الطلب الهجري"),
    ("Purchase Order", "transaction_date", "تاريخ أمر الشراء الهجري"),
    ("Delivery Note", "posting_date", "تاريخ التسليم الهجري"),
    ("Quotation", "transaction_date", "تاريخ العرض الهجري"),
    ("Stock Entry", "posting_date", "تاريخ الحركة الهجري"),
    ("Payment Entry", "posting_date", "تاريخ الدفع الهجري"),
    ("Journal Entry", "posting_date", "تاريخ القيد الهجري"),
    ("Leave Application", "from_date", "تاريخ البدء الهجري"),
]

CUSTOM_FIELDS = []
for doctype, source_field, label in HIJRI_DOCTYPES:
    CUSTOM_FIELDS.append(
        {
            "dt": doctype,
            "fieldname": "hijri_date_display",
            "fieldtype": "Read Only",
            "label": label,
            "insert_after": source_field,
            "read_only": 1,
            "no_copy": 1,
            "print_hide": 1,
            "report_hide": 0,
            "translatable": 0,
            "description": "يُعرض تلقائياً: التاريخ الهجري (أم القرى) للتاريخ أعلاه — النسخة العربية",
        }
    )


def setup():
    """إنشاء الحقول المخصصة عبر Frappe Custom Field."""
    import frappe

    from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

    create_custom_fields({"Custom Field": CUSTOM_FIELDS}, update=True)
    frappe.db.commit()
    print("تمت إضافة حقول التاريخ الهجري إلى %d نموذج" % len(HIJRI_DOCTYPES))


def patch_sales_invoice():
    """تحديث تاريخ الفاتورة الهجري عند الحفظ — يُربط عبر doc_events في hooks.py."""
    import frappe

    from erpnext.arabic_utils.hijri import gregorian_to_hijri, format_hijri_ar

    if frappe.flags.in_install or frappe.flags.in_patch:
        return
    if not frappe.db.has_column(frappe.utils.get_table_name("Sales Invoice"), "hijri_date_display"):
        return
    if not frappe.get_meta("Sales Invoice").has_field("hijri_date_display"):
        return
    if frappe.get_doc().posting_date:
        hijri_text = format_hijri_ar(frappe.utils.getdate(frappe.get_doc().posting_date).strftime("%Y-%m-%d"))
        frappe.get_doc().db_set("hijri_date_display", hijri_text)


def on_sales_invoice_update(doc, method=None):
    """doc_event: يحسب التاريخ الهجري عند حفظ فاتورة المبيعات."""
    if not doc.posting_date:
        return
    try:
        doc.hijri_date_display = format_hijri_ar(str(doc.posting_date))
    except Exception:
        doc.hijri_date_display = ""

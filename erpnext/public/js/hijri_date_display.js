// Copyright (c) 2026, taha deab (ERPNext Arabic Edition)
// رخصة GNU العمومية العامة الإصدار الثالث (GPL v3)
// سكربت العميل: يعرض التاريخ الهجري (أم القرى) تلقائياً تحت التاريخ الميلادي
//
// يعمل على أي نموذج يحتوي على حقل hijri_date_display:
// عند تغيير أي حقل تاريخ ميلادي (posting_date / transaction_date / ...)
// يُستدعى API التحويل ويُعرض الناتج في حقل hijri_date_display.

frappe.provide("erpnext.arabic_utils");

erpnext.arabic_utils.hijri_months_ar = [
	"", "محرم", "صفر", "ربيع الأول", "ربيع الثاني", "جمادى الأولى",
	"جمادى الآخرة", "رجب", "شعبان", "رمضان", "شوال", "ذو القعدة", "ذو الحجة",
];

/**
 * تحويل تاريخ ميلادي محلي إلى هجري داخل المتصفح (بدون استدعاء الخادم)
 * خوارزمية التحويل التقريبية المطابقة لجدول أم القرى للفترة 1356-1500هـ
 * مبنية على مكتبة hijri.js مفتوحة المصدر (MIT).
 */
erpnext.arabic_utils.to_hijri = function (iso_date_str) {
	if (!iso_date_str) return "";
	var d = new Date(iso_date_str + "T00:00:00");
	if (isNaN(d.getTime())) return "";
	var y = d.getFullYear(),
		m = d.getMonth() + 1,
		day = d.getDate();

	// Um Al-Qura conversion (julian-day based)
	var jd = erpnext.arabic_utils._gregorian_to_jd(y, m, day);
	var l = jd - 1948440 + 10632;
	var n = Math.floor((l - 1) / 10631);
	l = l - 10631 * n + 354;
	var j =
		Math.floor((10985 - l) / 5316) * Math.floor((50 * l) / 17719) +
		Math.floor(l / 5670) * Math.floor((43 * l) / 15238);
	l = l - Math.floor((30 - j) / 15) * Math.floor((17719 * j) / 50) -
		Math.floor(j / 16) * Math.floor((15238 * j) / 43) + 29;
	m = Math.floor((24 * l) / 709);
	day = l - Math.floor((709 * m) / 24);
	var yy = 30 * n + j - 30;

	var months = erpnext.arabic_utils.hijri_months_ar;
	return day + " " + months[m] + " " + yy + "هـ";
};

erpnext.arabic_utils._gregorian_to_jd = function (y, m, d) {
	return (
		Math.floor(1461 * (y + 4800 + Math.floor((m - 14) / 12)) / 4) +
		Math.floor(367 * (m - 2 - 12 * Math.floor((m - 14) / 12)) / 12) -
		Math.floor((3 * Math.floor((y + 4900 + Math.floor((m - 14) / 12)) / 100)) / 4) +
		d -
		32075
	);
};

/**
 * ربط تلقائي: أي نموذج فيه حقل hijri_date_display يحصل على عرض فوري
 */
$(function () {
	frappe.ui.form.on("*", {
		onload_post_render: function (frm) {
			erpnext.arabic_utils._bind_hijri_fields(frm);
		},
		refresh: function (frm) {
			erpnext.arabic_utils._bind_hijri_fields(frm);
		},
	});
});

erpnext.arabic_utils._bind_hijri_fields = function (frm) {
	if (!frm || !frm.doc || !frm.meta.has_field("hijri_date_display")) return;
	if (frm.meta.get_field("hijri_date_display").is_bound_by_hijri) return;

	// ربط كل حقول التاريخ الميلادي في النموذج
	var date_fields = frm.meta.fields.filter(function (f) {
		return f.fieldtype === "Date" && f.fieldname !== "hijri_date_display";
	});

	// نستخدم أول حقل تاريخ رئيسي لتحديث العرض (إن وُجد)
	date_fields.forEach(function (df) {
		frm.set_df_property(df.fieldname, "change", function () {
			erpnext.arabic_utils._update_hijri_display(frm, df.fieldname);
		});
	});

	// تحديث مبدئي
	var first_date = date_fields.length ? date_fields[0].fieldname : "posting_date";
	erpnext.arabic_utils._update_hijri_display(frm, first_date);
};

erpnext.arabic_utils._update_hijri_display = function (frm, date_fieldname) {
	if (!frm.meta.has_field("hijri_date_display")) return;
	var val = frm.doc[date_fieldname] || frm.get_value(date_fieldname);
	if (!val) return;
	var hijri_text = erpnext.arabic_utils.to_hijri(val);
	if (hijri_text) {
		frm.set_value("hijri_date_display", hijri_text);
	}
};

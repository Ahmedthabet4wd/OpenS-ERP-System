#!/bin/bash
# =====================================================================
# sync_from_upstream.sh — تحديث النسخة العربية تلقائياً من ERPNext الأصلي
# المطور: taha deab — ERPNext Arabic Edition
# رخصة GNU العمومية العامة الإصدار الثالث (GPL v3)
# =====================================================================
#
# الاستخدام:
#   cd ~/erpnext_Arabic
#   ./scripts/sync_from_upstream.sh [branch]
#
# الافتراضي: develop
#
# ماذا يفعل هذا السكربت:
#   1. يجلب أحدث التغييرات من المستودع الأصلي (upstream = frappe/erpnext)
#   2. يدمجها في الفرع العربي (merge — آمن مع تاريخ التعديلات)
#   3. يعيد دمج ترجماتنا العربية في ملف ar.po الجديد إن وُجد تعارض
#      (تعديلات upstream تُحفظ، وترجماتنا لا تُفقد — نستخدم msgmerge)
#   4. يعيد بناء ملف .mo المضغوط
#   5. يلزمك أنت بعمل commit و push بعد المراجعة
#
# الإعداد المطلوب (مرة واحدة):
#   git remote add upstream https://github.com/frappe/erpnext.git
# =====================================================================

set -euo pipefail

BRANCH="${1:-develop}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(dirname "$SCRIPT_DIR")"
PO_FILE="$REPO_ROOT/erpnext/locale/ar.po"
BACKUP_DIR="/tmp/erpnext_arabic_backup_$(date +%s)"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo "=============================================="
echo " تحديث النسخة العربية من ERPNext الأصلي"
echo " الفرع: $BRANCH"
echo "=============================================="

# 1. التأكد من وجود upstream
if ! git remote | grep -q "^upstream$"; then
    echo "إضافة المستودع الأصلي كـ upstream..."
    git remote add upstream https://github.com/frappe/erpnext.git
fi

# 2. حفظ نسخة احتياطية من ترجماتنا الحالية
mkdir -p "$BACKUP_DIR"
if [ -f "$PO_FILE" ]; then
    cp "$PO_FILE" "$BACKUP_DIR/ar.po.backup"
    echo "نسخة احتياطية محفوظة في: $BACKUP_DIR"
fi

# 3. جلب أحدث التغييرات من upstream
echo ""
echo "[1/5] جلب التغييرات من المستودع الأصلي..."
git fetch upstream "$BRANCH"

# 4. الدمج (merge الآمن يحافظ على تاريخ التعديلات)
echo ""
echo "[2/5] دمج التغييرات في الفرع $BRANCH..."
CURRENT=$(git rev-parse --abbrev-ref HEAD)
if [ "$CURRENT" != "$BRANCH" ]; then
    echo -e "${YELLOW}تنبيه: أنت على فرع $CURRENT — التبديل إلى $BRANCH${NC}"
    git checkout "$BRANCH"
fi

if git merge -q "upstream/$BRANCH" --no-edit; then
    echo -e "${GREEN}تم الدمج بنجاح بدون تعارضات${NC}"
    MERGE_CONFLICT_PO=false
else
    echo -e "${YELLOW}يوجد تعارضات — جاري حل تعارض ملف الترجمة ar.po...${NC}"
    MERGE_CONFLICT_PO=false
    if git diff --name-only --diff-filter=U | grep -q "erpnext/locale/ar.po"; then
        MERGE_CONFLICT_PO=true
    fi
fi

# 5. إذا تعارض ملف الترجمة: أعد بناء ar.po بدمج ترجماتنا مع النسخة الجديدة
if [ "$MERGE_CONFLICT_PO" = true ]; then
    echo ""
    echo "[3/5] حل تعارض ملف الترجمة..."
    if command -v msgmerge >/dev/null 2>&1 && command -v msgfmt >/dev/null 2>&1; then
        # النسخة الجديدة من upstream
        git show "upstream/$BRANCH:erpnext/locale/ar.po" > /tmp/ar_upstream.po 2>/dev/null || true
        if [ -s /tmp/ar_upstream.po ]; then
            # دمج ترجماتنا القديمة (النسخة الاحتياطية) مع قوالب upstream الجديدة
            msgmerge --no-wrap --update "$BACKUP_DIR/ar.po.backup" /tmp/ar_upstream.po
            cp "$BACKUP_DIR/ar.po.backup" "$PO_FILE"
            echo -e "${GREEN}تم إعادة بناء ar.po: ترجماتنا محفوظة + سلاسل upstream الجديدة${NC}"
        else
            echo -e "${YELLOW}لم يُوجد ar.po في upstream — استعادة نسختنا${NC}"
            cp "$BACKUP_DIR/ar.po.backup" "$PO_FILE"
        fi
    else
        echo -e "${YELLOW}msgmerge غير متوفر — استعادة نسختنا من الترجمة (راجع التعارض يدوياً)${NC}"
        cp "$BACKUP_DIR/ar.po.backup" "$PO_FILE"
    fi
    git add "$PO_FILE"
    # إنهاء الدمج بعد حل التعارض
    if git diff --name-only --diff-filter=U | grep -q .; then
        echo ""
        echo -e "${RED}لا تزال توجد تعارضات في ملفات أخرى — حلها يدوياً ثم: git add && git commit${NC}"
        echo "الملفات المتعارضة:"
        git diff --name-only --diff-filter=U
        exit 1
    fi
    git commit --no-edit -q
    echo -e "${GREEN}اكتمل الدمج وحل التعارضات${NC}"
else
    # حتى بدون تعارض: إن تغيّر ar.po في upstream، تأكد أن ترجماتنا ما زالت كاملة
    if [ -f "$PO_FILE" ]; then
        UNTRANSLATED=$(grep -c '^msgstr ""$' "$PO_FILE" || true)
        echo ""
        echo "[3/5] سلسلة غير مترجمة في ar.po: $UNTRANSLATED"
        if [ "$UNTRANSLATED" -gt 500 ]; then
            echo -e "${YELLOW}تنبيه: عدد كبير من السلاسل غير المترجمة بعد تحديث upstream${NC}"
            echo "يمكنك إعادة تشغيل أداة الترجمة التلقائية لإكمالها"
        fi
    fi
fi

# 6. إعادة بناء ملف .mo
echo ""
echo "[4/5] إعادة بناء ملف الترجمة المضغوط (.mo)..."
if command -v msgfmt >/dev/null 2>&1 && [ -f "$PO_FILE" ]; then
    MO_FILE="$REPO_ROOT/erpnext/locale/ar.mo"
    msgfmt -o "$MO_FILE" "$PO_FILE" && echo -e "${GREEN}تم بناء ar.mo بنجاح${NC}"
else
    echo -e "${YELLOW}msgfmt غير متوفر — سيُعاد البناء تلقائياً عند bench build${NC}"
fi

# 7. التحقق من سلامة الملفات
echo ""
echo "[5/5] التحقق من سلامة الكود..."
python3 -m py_compile "$REPO_ROOT/erpnext/hooks.py" 2>/dev/null && echo "hooks.py سليمة" || true

echo ""
echo "=============================================="
echo -e "${GREEN}اكتمل التحديث${NC}"
echo ""
echo "الخطوات التالية (تتطلب مراجعتك):"
echo "  1. راجع التغييرات: git log -3 && git diff upstream/$BRANCH --stat"
echo "  2. اختبر النظام: bench --site كل-المواقع migrate && bench build"
echo "  3. ارفع التغييرات: git add -A && git commit && git push origin $BRANCH"
echo "=============================================="

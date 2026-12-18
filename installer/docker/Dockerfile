##############################################################################
# Dockerfile — ERPNext Arabic Edition
# يبني صورة Docker كاملة تحتوي على النسخة العربية المترجمة من ERPNext.
# مبني على بنية frappe/bench الرسمية مع تطبيق erpnext_Arabic (فرع develop).
# المطور: taha deab
##############################################################################

FROM frappe/bench:latest

USER root

# تثبيت الأدوات الأساسية اللازمة داخل الحاوية (nginx لخدمة الواجهة)
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    wait-for-it \
    jq \
    nginx \
    && rm -rf /var/lib/apt/lists/*

# إدخال سكربت تشغيل nginx وقالب الإعدادات (مأخوذ من frappe_docker الرسمي)
COPY nginx-entrypoint.sh /usr/local/bin/nginx-entrypoint.sh
COPY nginx-template.conf /templates/nginx/frappe.conf.template
COPY security_headers.conf /etc/nginx/snippets/security_headers.conf
RUN chmod 755 /usr/local/bin/nginx-entrypoint.sh \
    && rm -rf /var/lib/apt/lists/* \
    && rm -fr /etc/nginx/sites-enabled/default \
    && ln -sf /dev/stdout /var/log/nginx/access.log \
    && ln -sf /dev/stderr /var/log/nginx/error.log \
    && touch /run/nginx.pid \
    && chown -R frappe:frappe /etc/nginx /var/log/nginx /var/lib/nginx /run/nginx.pid

USER frappe

# إنشاء مجلد bench وتجهيز التطبيق
RUN bench init --skip-redis-config-generation --frappe-branch version-15 frappe-bench && \
    cd frappe-bench && \
    bench get-app --branch develop --resolve-deps https://github.com/tahadeab/erpnext_Arabic.git && \
    rm -rf apps/frappe/.git && \
    rm -rf apps/erpnext/.git

# ضبط إعدادات bench الافتراضية
WORKDIR /home/frappe/frappe-bench
RUN bench set-config -g db_host db && \
    bench set-config -gp db_port 3306 && \
    bench set-config -g redis_cache "redis://redis-cache:6379" && \
    bench set-config -g redis_queue "redis://redis-queue:6379" && \
    bench set-config -g redis_socketio "redis://redis-socketio:6379" && \
    bench set-config -gp socketio_port 9000 && \
    bench build

USER root

# نقل سكربتات التشغيل من الصورة الرسمية frappe/erpnext (بصلاحيات root)
COPY --from=frappe/erpnext:v16.32.0 /usr/local/bin/start.sh /usr/local/bin/start.sh
COPY --from=frappe/erpnext:v16.32.0 /usr/local/bin/entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod 755 /usr/local/bin/start.sh /usr/local/bin/entrypoint.sh

USER frappe

# الأمر الافتراضي عند تشغيل الحاوية (مطابق للصورة الرسمية frappe/erpnext)
CMD ["start.sh"]

# المنفذ الافتراضي لواجهة الويب
EXPOSE 8000 9000

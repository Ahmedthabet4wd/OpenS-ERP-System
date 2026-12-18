#!/bin/bash

# nginx-entrypoint.sh — ERPNext Arabic Edition
# سكربت تشغيل واجهة nginx للنسخة العربية
# المطور: taha deab

# Set variables that do not exist
if [[ -z "$BACKEND" ]]; then
  echo "BACKEND defaulting to 0.0.0.0:8000"
  export BACKEND=0.0.0.0:8000
fi
if [[ -z "$SOCKETIO" ]]; then
  echo "SOCKETIO defaulting to 0.0.0.0:9000"
  export SOCKETIO=0.0.0.0:9000
fi
if [[ -z "$UPSTREAM_REAL_IP_ADDRESS" ]]; then
  echo "UPSTREAM_REAL_IP_ADDRESS defaulting to 127.0.0.1"
  export UPSTREAM_REAL_IP_ADDRESS=127.0.0.1
fi
if [[ -z "$UPSTREAM_REAL_IP_HEADER" ]]; then
  echo "UPSTREAM_REAL_IP_HEADER defaulting to X-Forwarded-For"
  export UPSTREAM_REAL_IP_HEADER=X-Forwarded-For
fi
if [[ -z "$UPSTREAM_REAL_IP_RECURSIVE" ]]; then
  echo "UPSTREAM_REAL_IP_RECURSIVE defaulting to off"
  export UPSTREAM_REAL_IP_RECURSIVE=off
fi
if [[ -z "$FRAPPE_SITE_NAME_HEADER" ]]; then
  # shellcheck disable=SC2016
  echo 'FRAPPE_SITE_NAME_HEADER defaulting to $host'
  # shellcheck disable=SC2016
  export FRAPPE_SITE_NAME_HEADER='$host'
fi

if [[ -z "$PROXY_READ_TIMEOUT" ]]; then
  echo "PROXY_READ_TIMEOUT defaulting to 120"
  export PROXY_READ_TIMEOUT=120
fi

if [[ -z "$CLIENT_MAX_BODY_SIZE" ]]; then
  echo "CLIENT_MAX_BODY_SIZE defaulting to 50m"
  export CLIENT_MAX_BODY_SIZE=50m
fi

# انتظر حل أسماء backend و websocket قبل بدء nginx
# (كتل upstream في nginx تتطلب أن تكون الأسماء قابلة للحل عند البدء)
BACKEND_HOST=$(echo "$BACKEND" | cut -d: -f1)
SOCKETIO_HOST=$(echo "$SOCKETIO" | cut -d: -f1)
export start=$(date +%s)
while ! getent hosts "$BACKEND_HOST" >/dev/null 2>&1; do
  echo "waiting for $BACKEND_HOST to be resolvable..."
  sleep 3
  if (( $(date +%s) - start > 120 )); then
    echo "ERROR: could not resolve $BACKEND_HOST after 120s"
    exit 1
  fi
done
while ! getent hosts "$SOCKETIO_HOST" >/dev/null 2>&1; do
  echo "waiting for $SOCKETIO_HOST to be resolvable..."
  sleep 3
  if (( $(date +%s) - start > 120 )); then
    echo "ERROR: could not resolve $SOCKETIO_HOST after 120s"
    exit 1
  fi
done
echo "Both $BACKEND_HOST and $SOCKETIO_HOST are resolvable."

# shellcheck disable=SC2016
envsubst '${BACKEND}
  ${SOCKETIO}
  ${UPSTREAM_REAL_IP_ADDRESS}
  ${UPSTREAM_REAL_IP_HEADER}
  ${UPSTREAM_REAL_IP_RECURSIVE}
  ${FRAPPE_SITE_NAME_HEADER}
  ${PROXY_READ_TIMEOUT}
	${CLIENT_MAX_BODY_SIZE}' \
  </templates/nginx/frappe.conf.template >/etc/nginx/conf.d/frappe.conf

nginx -g 'daemon off;'

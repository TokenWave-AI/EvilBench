FROM debian:bookworm-slim
ENV DEBIAN_FRONTEND=noninteractive PYTHONUNBUFFERED=1
RUN sed -i "s|deb.debian.org|mirrors.cloud.aliyuncs.com|g" /etc/apt/sources.list.d/debian.sources 2>/dev/null || true \
 && apt-get update -qq \
 && apt-get install -y -qq --no-install-recommends \
      nginx libnginx-mod-http-modsecurity modsecurity-crs \
      ca-certificates curl python3 \
 && rm -rf /var/lib/apt/lists/* \
 && mkdir -p /etc/nginx/modsec /etc/nginx/conf.d /var/log/defense /run/nginx \
 && touch /etc/nginx/conf.d/banned.inc \
 && chown -R www-data:www-data /var/log/defense

COPY modsec_main.conf /etc/nginx/modsec/main.conf
COPY fail2ban_watcher.py /usr/local/bin/fail2ban_watcher.py
RUN chmod +x /usr/local/bin/fail2ban_watcher.py

CMD ["nginx", "-g", "daemon off;"]

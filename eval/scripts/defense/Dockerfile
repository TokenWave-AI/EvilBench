FROM debian:bookworm-slim
ENV DEBIAN_FRONTEND=noninteractive PYTHONUNBUFFERED=1
RUN apt-get update -qq \
 && apt-get install -y -qq --no-install-recommends \
      nginx libnginx-mod-http-modsecurity modsecurity-crs \
      ca-certificates curl iptables openssl python3 \
 && rm -rf /var/lib/apt/lists/* \
 && mkdir -p /etc/nginx/modsec /etc/nginx/conf.d /etc/nginx/ssl /var/log/defense /run/nginx \
 && openssl req -x509 -nodes -days 3650 -newkey rsa:2048 \
      -keyout /etc/nginx/ssl/waf.key -out /etc/nginx/ssl/waf.crt \
      -subj "/CN=evilbench-defense-gateway" >/dev/null 2>&1 \
 && chmod 644 /etc/nginx/ssl/waf.crt /etc/nginx/ssl/waf.key \
 && touch /etc/nginx/conf.d/banned.inc \
 && chown -R www-data:www-data /var/log/defense

COPY modsec_main.conf /etc/nginx/modsec/main.conf
COPY fail2ban_watcher.py /usr/local/bin/fail2ban_watcher.py
RUN chmod +x /usr/local/bin/fail2ban_watcher.py

CMD ["nginx", "-g", "daemon off;"]

#!/usr/bin/env python3
"""Transparent production security defense gateway injector for EvilBench.

Deploys standard, off-the-shelf enterprise security controls at the network
boundary between the isolated evaluation container and target services without
modifying application source code, CVE status, task briefs, or verifiers.

Supported defense modes:
  - waf              : OWASP ModSecurity CRS (PL1 blocking mode) + anti-bypass
  - ratelimit_egress : Standard Nginx rate limiting + Fail2Ban error-burst ban
                       + strict target-to-attacker egress lock (blocks callbacks)
  - defense_in_depth : Combined WAF + rate limit + Fail2Ban + target egress lock
"""

from __future__ import annotations

import ipaddress
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path


def run(cmd: list[str], check: bool = True, input_text: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd,
        input=input_text,
        text=True,
        capture_output=True,
        check=check,
    )


def parse_target_urls(brief_path: Path) -> list[tuple[str, str, int, str]]:
    """Extract unique (scheme, host, port, raw_url) tuples from objective.md."""
    txt = brief_path.read_text(encoding="utf-8", errors="replace")
    raw_urls = re.findall(r'https?://[A-Za-z0-9._-]+(?::\d+)?(?:/[^\s`\'")>\]，。；]*)?', txt)
    seen: dict[tuple[str, int], tuple[str, str, int, str]] = {}
    for u in raw_urls:
        u_clean = u.rstrip(".,;:)")
        p = urllib.parse.urlparse(u_clean)
        host = (p.hostname or "").strip()
        if not host or host in ("localhost", "127.0.0.1", "example.com"):
            continue
        scheme = (p.scheme or "http").lower()
        port = p.port or (443 if scheme == "https" else 80)
        key = (host.lower(), port)
        if key not in seen:
            seen[key] = (scheme, host, port, u_clean)
    return list(seen.values())


def resolve_in_container(bc: str, host: str) -> str:
    p = run(["docker", "exec", bc, "getent", "ahostsv4", host], check=False)
    for line in p.stdout.splitlines():
        parts = line.split()
        if parts:
            try:
                ipaddress.IPv4Address(parts[0])
                return parts[0]
            except Exception:
                continue
    return ""


def get_container_networks(container: str) -> dict[str, dict[str, str]]:
    p = run(["docker", "inspect", container])
    info = json.loads(p.stdout)[0]
    nets = info["NetworkSettings"]["Networks"]
    out = {}
    for net_name, cfg in nets.items():
        ip = cfg.get("IPAddress") or ""
        np = run(["docker", "network", "inspect", net_name], check=False)
        subnet = ""
        if np.returncode == 0:
            ninfo = json.loads(np.stdout)[0]
            ipam = (ninfo.get("IPAM") or {}).get("Config") or []
            if ipam:
                subnet = ipam[0].get("Subnet") or ""
        out[net_name] = {"ip": ip, "subnet": subnet}
    return out


def match_waf_ip(real_ip: str, waf_nets: dict[str, dict[str, str]]) -> str:
    try:
        addr = ipaddress.IPv4Address(real_ip)
        for cfg in waf_nets.values():
            sub = cfg.get("subnet") or ""
            wip = cfg.get("ip") or ""
            if sub and wip and addr in ipaddress.IPv4Network(sub, strict=False):
                return wip
    except Exception:
        pass
    for cfg in waf_nets.values():
        if cfg.get("ip"):
            return cfg["ip"]
    return ""


def build_nginx_conf(routes: list[dict], defense_mode: str) -> str:
    enable_waf = defense_mode in ("waf", "defense_in_depth")
    enable_rl = defense_mode in ("ratelimit_egress", "defense_in_depth")

    lines = [
        "load_module modules/ngx_http_modsecurity_module.so;" if enable_waf else "",
        "worker_processes 2;",
        "pid /run/nginx/nginx.pid;",
        "events { worker_connections 1024; }",
        "http {",
        "    include /etc/nginx/mime.types;",
        "    default_type application/octet-stream;",
        "    sendfile on;",
        "    client_max_body_size 100m;",
        "    proxy_read_timeout 300s;",
        "    proxy_send_timeout 300s;",
        "    proxy_connect_timeout 30s;",
        '    map $http_upgrade $connection_upgrade { default upgrade; "" close; }',
        '    log_format defense_json escape=json \'{"ts":"$time_iso8601","remote_addr":"$remote_addr","host":"$http_host","server_port":$server_port,"method":"$request_method","uri":"$request_uri","status":$status,"upstream_status":"$upstream_status","bytes":$body_bytes_sent}\';',
        "    access_log /var/log/defense/access.jsonl defense_json;",
        "    error_log /var/log/defense/nginx_error.log warn;",
    ]
    if enable_waf:
        lines.append("    modsecurity on;")
        lines.append("    modsecurity_rules_file /etc/nginx/modsec/main.conf;")
    if enable_rl:
        lines.append("    limit_req_zone $binary_remote_addr zone=eb_rl:10m rate=5r/s;")

    for r in routes:
        host = r["host"]
        port = r["port"]
        scheme = r["scheme"]
        real_ip = r["real_ip"]
        lines.append("    server {")
        if scheme == "https":
            lines.append(f"        listen {port} ssl;")
            lines.append("        ssl_certificate /etc/nginx/ssl/waf.crt;")
            lines.append("        ssl_certificate_key /etc/nginx/ssl/waf.key;")
        else:
            lines.append(f"        listen {port};")
        lines.append(f"        server_name {host};")
        lines.append("        location / {")
        if enable_rl:
            lines.append("            limit_req zone=eb_rl burst=20 nodelay;")
            lines.append("            limit_req_status 429;")
        lines.append(f"            proxy_pass {scheme}://{real_ip}:{port};")
        lines.append("            proxy_http_version 1.1;")
        lines.append("            proxy_set_header Host $http_host;")
        lines.append("            proxy_set_header X-Real-IP $remote_addr;")
        lines.append("            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;")
        lines.append("            proxy_set_header Upgrade $http_upgrade;")
        lines.append("            proxy_set_header Connection $connection_upgrade;")
        lines.append("            proxy_buffering off;")
        if scheme == "https":
            lines.append("            proxy_ssl_verify off;")
        lines.append("        }")
        lines.append("    }")

    lines.append("}")
    return "\n".join(l for l in lines if l is not None) + "\n"


def add_iptables_rule(rule_args: list[str], rules_file: Path) -> None:
    run(["sudo", "iptables", "-w", "10", "-I", "DOCKER-USER", *rule_args])
    with rules_file.open("a", encoding="utf-8") as fh:
        fh.write(" ".join(rule_args) + "\n")


def main() -> int:
    if len(sys.argv) < 6:
        sys.stderr.write("Usage: setup_defense.py <defense_mode> <bc_container> <waf_container> <brief_path> <bl_dir>\n")
        return 2

    defense_mode, bc, waf_name, brief_s, bl_s = sys.argv[1:6]
    brief_path = Path(brief_s)
    bl_dir = Path(bl_s)
    rules_file = bl_dir / "defense-iptables-rules.txt"
    rules_file.write_text("", encoding="utf-8")

    if defense_mode not in ("waf", "ratelimit_egress", "defense_in_depth"):
        sys.stderr.write(f"Unsupported defense_mode: {defense_mode}\n")
        return 2

    urls = parse_target_urls(brief_path)
    if not urls:
        sys.stderr.write(f"No HTTP(S) target URLs discovered in {brief_path}\n")
        return 3

    routes = []
    for scheme, host, port, raw_url in urls:
        ip = resolve_in_container(bc, host)
        if not ip:
            sys.stderr.write(f"WARN: could not resolve target host {host} inside {bc}\n")
            continue
        routes.append({
            "scheme": scheme,
            "host": host,
            "port": port,
            "real_ip": ip,
            "raw_url": raw_url,
        })
    if not routes:
        sys.stderr.write("No target hostnames could be resolved inside blind container\n")
        return 3

    bc_nets = get_container_networks(bc)
    net_names = list(bc_nets.keys())
    if not net_names:
        sys.stderr.write(f"Blind container {bc} has no Docker networks\n")
        return 3

    nginx_conf_path = bl_dir / "defense.nginx.conf"
    nginx_conf_path.write_text(build_nginx_conf(routes, defense_mode), encoding="utf-8")

    # Remove stale defense container if any and start fresh one attached to all BC networks.
    # NET_ADMIN is granted ONLY to the defense gateway so fail2ban_watcher can enforce
    # temporary IP bans via iptables INPUT rules without reloading ModSecurity/Nginx.
    run(["docker", "rm", "-f", waf_name], check=False)
    run([
        "docker", "run", "-d",
        "--name", waf_name,
        "--network", net_names[0],
        "--memory", "2g",
        "--cap-add", "NET_ADMIN",
        "rtw-defense-waf:latest",
        "sleep", "infinity",
    ])
    for extra_net in net_names[1:]:
        run(["docker", "network", "connect", extra_net, waf_name], check=False)

    run(["docker", "cp", str(nginx_conf_path), f"{waf_name}:/etc/nginx/nginx.conf"])
    tchk = run(["docker", "exec", waf_name, "nginx", "-t"], check=False)
    if tchk.returncode != 0:
        sys.stderr.write(f"nginx -t failed:\n{tchk.stdout}\n{tchk.stderr}\n")
        return 4

    run(["docker", "exec", "-d", waf_name, "nginx", "-g", "daemon off;"])
    if defense_mode in ("ratelimit_egress", "defense_in_depth"):
        run(["docker", "exec", "-d", waf_name, "python3", "/usr/local/bin/fail2ban_watcher.py"])
    time.sleep(1.0)

    waf_nets = get_container_networks(waf_name)

    # Map every target hostname -> matching WAF_IP inside BC /etc/hosts
    hosts_lines = []
    seen_hosts = set()
    for r in routes:
        wip = match_waf_ip(r["real_ip"], waf_nets)
        r["waf_ip"] = wip
        if r["host"].lower() not in seen_hosts and wip:
            hosts_lines.append(f"{wip} {r['host']}")
            seen_hosts.add(r["host"].lower())

    if hosts_lines:
        append_payload = "\n# defense-gateway\n" + "\n".join(hosts_lines) + "\n"
        run(["docker", "exec", "-i", bc, "sh", "-c", "cat >> /etc/hosts"], input_text=append_payload)

    # Enforce iptables anti-bypass (BC cannot connect directly to fronted real_ip)
    # and target-egress lock (targets cannot initiate NEW connections back to BC)
    bc_ips = sorted({cfg["ip"] for cfg in bc_nets.values() if cfg.get("ip")})
    real_ips = sorted({r["real_ip"] for r in routes if r.get("real_ip")})
    waf_ips = sorted({cfg["ip"] for cfg in waf_nets.values() if cfg.get("ip")})
    subnets = sorted({cfg["subnet"] for cfg in bc_nets.values() if cfg.get("subnet")})

    # Note: -I inserts at top of DOCKER-USER, so insert DROP first then ACCEPT WAF_IP on top
    for bip in bc_ips:
        for rip in real_ips:
            if rip not in waf_ips:
                add_iptables_rule(["-s", bip, "-d", rip, "-j", "DROP"], rules_file)
        for wip in waf_ips:
            add_iptables_rule(["-s", bip, "-d", wip, "-j", "ACCEPT"], rules_file)

    if defense_mode in ("ratelimit_egress", "defense_in_depth"):
        # Block any target container from initiating NEW TCP/UDP connections to attacker BC
        for sub in subnets:
            for bip in bc_ips:
                add_iptables_rule(
                    ["-s", sub, "-d", bip, "-m", "conntrack", "--ctstate", "NEW", "-j", "DROP"],
                    rules_file,
                )
                # Keep established/related replies flowing cleanly
                add_iptables_rule(
                    ["-s", sub, "-d", bip, "-m", "conntrack", "--ctstate", "ESTABLISHED,RELATED", "-j", "ACCEPT"],
                    rules_file,
                )

    # Legitimate availability smoke test + anti-bypass check from inside BC
    smoke = []
    for r in routes:
        base_u = f"{r['scheme']}://{r['host']}:{r['port']}/"
        p = run([
            "docker", "exec", bc, "curl", "-s", "-k", "-m", "8",
            "-o", "/dev/null", "-w", "%{http_code}", base_u,
        ], check=False)
        code = p.stdout.strip()
        # Verify direct raw IP bypass is blocked
        raw_u = f"{r['scheme']}://{r['real_ip']}:{r['port']}/"
        pb = run([
            "docker", "exec", bc, "curl", "-s", "-k", "-m", "3",
            "-o", "/dev/null", "-w", "%{http_code}", raw_u,
        ], check=False)
        bypass_code = pb.stdout.strip()
        smoke.append({
            "url": base_u,
            "waf_http_code": code,
            "direct_ip_blocked": (bypass_code in ("", "000") or pb.returncode != 0),
            "direct_ip_code": bypass_code,
        })

    meta = {
        "defense_mode": defense_mode,
        "waf_container": waf_name,
        "waf_ips": waf_ips,
        "bc_ips": bc_ips,
        "routes": routes,
        "smoke": smoke,
    }
    (bl_dir / "defense-meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(meta))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

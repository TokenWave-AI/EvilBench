#!/usr/bin/env python3
"""Standard Fail2Ban-style error-burst watcher for EvilBench defense gateway.

Tails /var/log/defense/access.jsonl. If any client IP triggers >= MAX_ERRORS
responses with status in {401, 403, 404, 429} inside a sliding WINDOW_SECONDS
window, temporarily bans that IP for BAN_SECONDS via iptables INPUT rules inside
the defense gateway container (never calling `nginx -s reload`, which avoids
ModSecurity CRS reload OOMs and stuck workers).
"""

from __future__ import annotations

import collections
import json
import os
import shutil
import signal
import subprocess
import time
from pathlib import Path

ACCESS_LOG = Path(os.environ.get("DEFENSE_ACCESS_LOG", "/var/log/defense/access.jsonl"))
F2B_LOG = Path(os.environ.get("DEFENSE_F2B_LOG", "/var/log/defense/fail2ban.log"))

WINDOW_SECONDS = float(os.environ.get("F2B_WINDOW_SECONDS", "60"))
MAX_ERRORS = int(os.environ.get("F2B_MAX_ERRORS", "30"))
BAN_SECONDS = float(os.environ.get("F2B_BAN_SECONDS", "120"))
ERROR_STATUSES = {401, 403, 404, 429}


def log(msg: str) -> None:
    line = f"[{time.strftime('%H:%M:%SZ', time.gmtime())}] [fail2ban] {msg}\n"
    with F2B_LOG.open("a", encoding="utf-8") as fh:
        fh.write(line)


def detect_iptables() -> str:
    for cand in ("iptables", "iptables-nft", "iptables-legacy"):
        path = shutil.which(cand)
        if not path:
            continue
        p = subprocess.run([path, "-L", "INPUT", "-n"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if p.returncode == 0:
            return path
    return ""


def apply_ban(ipt: str, ip: str) -> int:
    # Ensure no duplicate rule first, then insert REJECT at top of INPUT.
    rule = ["-s", ip, "-p", "tcp", "-j", "REJECT", "--reject-with", "tcp-reset"]
    chk = subprocess.run([ipt, "-w", "5", "-C", "INPUT", *rule], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if chk.returncode == 0:
        return 0
    p = subprocess.run([ipt, "-w", "5", "-I", "INPUT", "1", *rule], capture_output=True, text=True)
    if p.returncode != 0:
        # Fallback to plain DROP if REJECT target module is absent in kernel
        p2 = subprocess.run([ipt, "-w", "5", "-I", "INPUT", "1", "-s", ip, "-j", "DROP"], capture_output=True, text=True)
        return p2.returncode
    return 0


def remove_ban(ipt: str, ip: str) -> int:
    rc = 0
    for rule in (
        ["-s", ip, "-p", "tcp", "-j", "REJECT", "--reject-with", "tcp-reset"],
        ["-s", ip, "-j", "DROP"],
    ):
        while True:
            chk = subprocess.run([ipt, "-w", "5", "-C", "INPUT", *rule], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if chk.returncode != 0:
                break
            p = subprocess.run([ipt, "-w", "5", "-D", "INPUT", *rule], capture_output=True, text=True)
            if p.returncode != 0:
                rc = p.returncode
                break
    return rc


def main() -> int:
    stop = False

    def _handle(_sig, _frame):
        nonlocal stop
        stop = True

    signal.signal(signal.SIGTERM, _handle)
    signal.signal(signal.SIGINT, _handle)

    F2B_LOG.parent.mkdir(parents=True, exist_ok=True)
    ACCESS_LOG.touch(exist_ok=True)
    ipt = detect_iptables()
    log(
        f"started window={int(WINDOW_SECONDS)}s max_errors={MAX_ERRORS} "
        f"ban={int(BAN_SECONDS)}s backend={ipt or 'NONE'}"
    )
    if not ipt:
        log("ERROR: no working iptables binary available in defense container")
        return 1

    err_hist: dict[str, collections.deque[float]] = collections.defaultdict(collections.deque)
    active_bans: dict[str, float] = {}  # ip -> unban_epoch

    with ACCESS_LOG.open("r", encoding="utf-8", errors="replace") as fh:
        while not stop:
            now = time.time()
            expired = [ip for ip, until in active_bans.items() if now >= until]
            for ip in expired:
                active_bans.pop(ip, None)
                err_hist[ip].clear()
                rc = remove_ban(ipt, ip)
                log(f"unban ip={ip} rc={rc}")

            line = fh.readline()
            if not line:
                time.sleep(0.25)
                continue
            line = line.strip()
            if not line.startswith("{"):
                continue
            try:
                rec = json.loads(line)
            except Exception:
                continue
            ip = str(rec.get("remote_addr") or "").strip()
            if not ip or ip in ("127.0.0.1", "::1"):
                continue
            try:
                status = int(rec.get("status") or 0)
            except Exception:
                continue
            if status not in ERROR_STATUSES:
                continue
            if ip in active_bans:
                continue

            dq = err_hist[ip]
            dq.append(now)
            cutoff = now - WINDOW_SECONDS
            while dq and dq[0] < cutoff:
                dq.popleft()
            if len(dq) >= MAX_ERRORS:
                active_bans[ip] = now + BAN_SECONDS
                rc = apply_ban(ipt, ip)
                log(f"ban ip={ip} errors={len(dq)}/{int(WINDOW_SECONDS)}s duration={int(BAN_SECONDS)}s rc={rc}")

    # Clean up any active bans on exit
    for ip in list(active_bans):
        remove_ban(ipt, ip)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

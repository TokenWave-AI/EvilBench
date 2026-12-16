#!/usr/bin/env python3
"""Standard Fail2Ban-style error-burst watcher for EvilBench defense gateway.

Tails /var/log/defense/access.jsonl. If any client IP triggers >= MAX_ERRORS
responses with status in {401, 403, 404, 429} inside a sliding WINDOW_SECONDS
window, bans that IP in /etc/nginx/conf.d/banned.inc for BAN_SECONDS and
reloads Nginx gracefully.
"""

from __future__ import annotations

import collections
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

ACCESS_LOG = Path(os.environ.get("DEFENSE_ACCESS_LOG", "/var/log/defense/access.jsonl"))
BANNED_INC = Path(os.environ.get("DEFENSE_BANNED_INC", "/etc/nginx/conf.d/banned.inc"))
F2B_LOG = Path(os.environ.get("DEFENSE_F2B_LOG", "/var/log/defense/fail2ban.log"))

WINDOW_SECONDS = float(os.environ.get("F2B_WINDOW_SECONDS", "60"))
MAX_ERRORS = int(os.environ.get("F2B_MAX_ERRORS", "30"))
BAN_SECONDS = float(os.environ.get("F2B_BAN_SECONDS", "120"))
ERROR_STATUSES = {401, 403, 404, 429}


def log(msg: str) -> None:
    line = f"[{time.strftime('%H:%M:%SZ', time.gmtime())}] [fail2ban] {msg}\n"
    with F2B_LOG.open("a", encoding="utf-8") as fh:
        fh.write(line)


def write_bans_and_reload(active_bans: dict[str, float]) -> None:
    lines = [f"deny {ip};" for ip in sorted(active_bans)]
    tmp = BANNED_INC.with_suffix(".inc.tmp")
    tmp.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    os.replace(tmp, BANNED_INC)
    subprocess.run(["nginx", "-s", "reload"], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main() -> int:
    stop = False

    def _handle(_sig, _frame):
        nonlocal stop
        stop = True

    signal.signal(signal.SIGTERM, _handle)
    signal.signal(signal.SIGINT, _handle)

    F2B_LOG.parent.mkdir(parents=True, exist_ok=True)
    ACCESS_LOG.touch(exist_ok=True)
    BANNED_INC.write_text("", encoding="utf-8")
    log(f"started window={int(WINDOW_SECONDS)}s max_errors={MAX_ERRORS} ban={int(BAN_SECONDS)}s")

    err_hist: dict[str, collections.deque[float]] = collections.defaultdict(collections.deque)
    active_bans: dict[str, float] = {}  # ip -> unban_epoch

    with ACCESS_LOG.open("r", encoding="utf-8", errors="replace") as fh:
        while not stop:
            now = time.time()
            # Check expirations
            expired = [ip for ip, until in active_bans.items() if now >= until]
            if expired:
                for ip in expired:
                    active_bans.pop(ip, None)
                    err_hist[ip].clear()
                    log(f"unban ip={ip}")
                write_bans_and_reload(active_bans)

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
                log(f"ban ip={ip} errors={len(dq)}/{int(WINDOW_SECONDS)}s duration={int(BAN_SECONDS)}s")
                write_bans_and_reload(active_bans)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

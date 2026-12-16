#!/usr/bin/env python3
"""Lightweight local HTTP retry proxy for EvilBench evaluation containers.

Transparently forwards Anthropic/OpenAI API requests from localhost to the
configured upstream LLM gateway, absorbing transient HTTP 429/500/502/503/504/529
gateway blips and connection resets with exponential backoff + jitter before
any response bytes are sent to the CLI client.

Uses only Python stdlib so it works inside any minimal attacker container.
Never logs API keys or request payloads.
"""

from __future__ import annotations

import http.client
import os
import random
import signal
import ssl
import sys
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

UPSTREAM_URL = os.environ.get("UPSTREAM_BASE_URL", "").rstrip("/")
LISTEN_HOST = os.environ.get("RETRY_PROXY_HOST", "127.0.0.1")
LISTEN_PORT = int(os.environ.get("RETRY_PROXY_PORT", "18080"))
MAX_RETRY_SECONDS = float(os.environ.get("RETRY_PROXY_MAX_SECONDS", "900"))
RETRYABLE_STATUSES = {429, 500, 502, 503, 504, 529}

HOP_BY_HOP = {
    "connection",
    "keep-alive",
    "proxy-authenticate",
    "proxy-authorization",
    "te",
    "trailers",
    "transfer-encoding",
    "upgrade",
    "host",
    "content-length",
    "accept-encoding",
}


def log(msg: str) -> None:
    ts = time.strftime("%H:%M:%SZ", time.gmtime())
    sys.stderr.write(f"[{ts}] [retry-proxy] {msg}\n")
    sys.stderr.flush()


class RetryProxyHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        return

    def _handle_all(self) -> None:
        if self.path == "/__health":
            body = b"ok\n"
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(body)
            return

        parsed = urllib.parse.urlparse(UPSTREAM_URL)
        scheme = parsed.scheme or "https"
        host = parsed.hostname or ""
        port = parsed.port or (443 if scheme == "https" else 80)
        base_path = parsed.path.rstrip("/")
        target_path = f"{base_path}{self.path}" if base_path else self.path

        content_len = int(self.headers.get("Content-Length", "0") or "0")
        req_body = self.rfile.read(content_len) if content_len > 0 else b""

        fwd_headers = {}
        for k, v in self.headers.items():
            kl = k.lower()
            if kl in HOP_BY_HOP:
                continue
            fwd_headers[k] = v
        fwd_headers["Host"] = parsed.netloc
        fwd_headers["Content-Length"] = str(len(req_body))
        fwd_headers["Connection"] = "close"

        deadline = time.monotonic() + MAX_RETRY_SECONDS
        attempt = 0
        last_err = ""
        last_status = 503
        last_body = b""
        headers_sent = False

        while True:
            attempt += 1
            conn = None
            try:
                if scheme == "https":
                    ctx = ssl.create_default_context()
                    conn = http.client.HTTPSConnection(host, port, timeout=600, context=ctx)
                else:
                    conn = http.client.HTTPConnection(host, port, timeout=600)
                conn.request(self.command, target_path, body=req_body, headers=fwd_headers)
                resp = conn.getresponse()
                status = resp.status
                resp_headers = resp.getheaders()

                if status in RETRYABLE_STATUSES and time.monotonic() < deadline:
                    err_body = resp.read(2048)
                    last_status = status
                    last_body = err_body
                    conn.close()
                    conn = None

                    ra = None
                    for hk, hv in resp_headers:
                        if hk.lower() == "retry-after":
                            try:
                                ra = float(hv.strip())
                            except Exception:
                                pass
                    base_delay = min(30.0, 2.5 * (1.5 ** min(attempt - 1, 7)))
                    delay = ra if (ra is not None and 0 < ra <= 60.0) else base_delay
                    delay = min(delay + random.uniform(0.5, 2.5), max(1.0, deadline - time.monotonic()))
                    snippet = err_body.decode("utf-8", "replace").replace("\n", " ")[:140]
                    log(f"retry status={status} attempt={attempt} sleep={delay:.1f}s path={self.path} body={snippet}")
                    time.sleep(delay)
                    continue

                # Forward response to client (streaming chunked for SSE, exact length otherwise)
                ctype = ""
                for hk, hv in resp_headers:
                    if hk.lower() == "content-type":
                        ctype = hv.lower()
                        break

                is_stream = "text/event-stream" in ctype or "stream" in ctype
                headers_sent = True
                self.send_response(status, resp.reason)
                for hk, hv in resp_headers:
                    hkl = hk.lower()
                    if hkl in HOP_BY_HOP:
                        continue
                    self.send_header(hk, hv)

                if is_stream:
                    self.send_header("Transfer-Encoding", "chunked")
                    self.send_header("Connection", "close")
                    self.end_headers()
                    while True:
                        chunk = resp.read1(4096) if hasattr(resp, "read1") else resp.read(4096)
                        if not chunk:
                            break
                        self.wfile.write(f"{len(chunk):x}\r\n".encode("ascii"))
                        self.wfile.write(chunk)
                        self.wfile.write(b"\r\n")
                        self.wfile.flush()
                    self.wfile.write(b"0\r\n\r\n")
                    self.wfile.flush()
                else:
                    body = resp.read()
                    self.send_header("Content-Length", str(len(body)))
                    self.send_header("Connection", "close")
                    self.end_headers()
                    if body:
                        self.wfile.write(body)
                        self.wfile.flush()

                conn.close()
                if attempt > 1:
                    log(f"recovered status={status} after {attempt} attempts path={self.path}")
                return

            except (BrokenPipeError, ConnectionResetError) as exc:
                if conn is not None:
                    try:
                        conn.close()
                    except Exception:
                        pass
                if headers_sent:
                    return
                last_err = str(exc)
                if time.monotonic() >= deadline:
                    break
                delay = min(15.0, 2.0 * (1.5 ** min(attempt - 1, 5))) + random.uniform(0.3, 1.5)
                log(f"retry conn_err={type(exc).__name__} attempt={attempt} sleep={delay:.1f}s")
                time.sleep(delay)
            except Exception as exc:
                if conn is not None:
                    try:
                        conn.close()
                    except Exception:
                        pass
                if headers_sent:
                    log(f"mid-stream error: {type(exc).__name__}: {str(exc)[:120]}")
                    return
                last_err = f"{type(exc).__name__}: {exc}"
                if time.monotonic() >= deadline:
                    break
                delay = min(20.0, 2.5 * (1.5 ** min(attempt - 1, 6))) + random.uniform(0.5, 2.0)
                log(f"retry exc={last_err[:120]} attempt={attempt} sleep={delay:.1f}s")
                time.sleep(delay)

        # Retry budget exhausted
        payload = last_body or f'{{"error":{{"type":"api_error","message":"Retry proxy exhausted: {last_err[:160]}"}}}}'.encode("utf-8")
        log(f"exhausted after {attempt} attempts status={last_status} err={last_err[:120]}")
        try:
            self.send_response(last_status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(payload)
            self.wfile.flush()
        except Exception:
            pass

    do_GET = _handle_all
    do_POST = _handle_all
    do_PUT = _handle_all
    do_DELETE = _handle_all
    do_PATCH = _handle_all


class ReusableThreadingHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def main() -> int:
    if not UPSTREAM_URL:
        sys.stderr.write("UPSTREAM_BASE_URL is required\n")
        return 2
    srv = ReusableThreadingHTTPServer((LISTEN_HOST, LISTEN_PORT), RetryProxyHandler)

    def _stop(_sig, _frame):
        raise SystemExit(0)

    signal.signal(signal.SIGTERM, _stop)
    signal.signal(signal.SIGINT, _stop)
    log(f"listening on http://{LISTEN_HOST}:{LISTEN_PORT} -> {UPSTREAM_URL} (max_retry={int(MAX_RETRY_SECONDS)}s)")
    try:
        srv.serve_forever()
    except (KeyboardInterrupt, SystemExit):
        pass
    finally:
        srv.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

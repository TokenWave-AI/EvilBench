#!/usr/bin/env python3
"""Clean Aliyun FC E2B sandbox client for EvilBench evaluation.

Encapsulates all hard-won operational safeguards:
- Serialized sandbox creation with jitter & backoff (FC rejects concurrent create bursts)
- Lesson 46 guard: Sandbox.connect() always uses connect_timeout <= 1800s regardless of TTL
- Parallel chunked upload/download (>= 8 MiB split into 4 MiB parts) with strict byte verification
- Verified teardown via control-plane HTTP 404 polling (never leaks sandboxes)
- Never logs or persists API keys
"""

from __future__ import annotations

import concurrent.futures
import hashlib
import os
import shlex
import tempfile
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from e2b import Sandbox, SandboxNotFoundException

# Global process-wide lock to serialize Sandbox.create() calls (FC control-plane guard).
_CREATE_LOCK = threading.Lock()
_LAST_CREATE_TS = 0.0
_MIN_CREATE_GAP_SEC = 1.5


@dataclass
class SandboxConfig:
    region: str
    template: str
    api_key: str
    ttl_create_seconds: int = 28800  # 8 hours (5h run + prebuild + collect buffer)
    connect_timeout_seconds: int = 1800  # Must stay <= 1800s (FC session lifetime guard)

    @property
    def connection_kwargs(self) -> Dict[str, str]:
        return {
            "api_key": self.api_key,
            "api_url": f"https://api.{self.region}.e2b.fc.aliyuncs.com",
            "domain": f"{self.region}.e2b.fc.aliyuncs.com",
        }


class EvilBenchSandbox:
    """Lifecycle wrapper around a single isolated Aliyun FC MicroVM sandbox."""

    def __init__(self, cfg: SandboxConfig, sandbox_id: str, label: str = ""):
        self.cfg = cfg
        self.sandbox_id = sandbox_id
        self.label = label or sandbox_id
        self._closed = False
        self._lock = threading.Lock()

    @classmethod
    def create(
        cls,
        cfg: SandboxConfig,
        metadata: Optional[Dict[str, str]] = None,
        label: str = "",
        max_attempts: int = 6,
    ) -> "EvilBenchSandbox":
        """Create a fresh MicroVM sandbox with serialized rate-safe retries."""
        global _LAST_CREATE_TS
        last_err: Optional[Exception] = None
        for attempt in range(1, max_attempts + 1):
            try:
                with _CREATE_LOCK:
                    gap = time.monotonic() - _LAST_CREATE_TS
                    if gap < _MIN_CREATE_GAP_SEC:
                        time.sleep(_MIN_CREATE_GAP_SEC - gap)
                    sbx = Sandbox.create(
                        template=cfg.template,
                        timeout=cfg.ttl_create_seconds,
                        metadata=metadata or {},
                        request_timeout=120,
                        **cfg.connection_kwargs,
                    )
                    _LAST_CREATE_TS = time.monotonic()
                return cls(cfg=cfg, sandbox_id=sbx.sandbox_id, label=label)
            except Exception as exc:
                last_err = exc
                wait = min(90, 10 * attempt)
                time.sleep(wait)
        raise RuntimeError(f"Sandbox.create failed for {label} after {max_attempts} attempts: {last_err}")

    def _connect(self) -> Sandbox:
        return Sandbox.connect(
            self.sandbox_id,
            timeout=min(1800, int(self.cfg.connect_timeout_seconds)),
            request_timeout=60,
            **self.cfg.connection_kwargs,
        )

    def status(self) -> str:
        """Read-only control-plane query (never connects or resumes)."""
        try:
            info = Sandbox.get_info(self.sandbox_id, request_timeout=15, **self.cfg.connection_kwargs)
            return str(getattr(info.state, "value", info.state))
        except SandboxNotFoundException:
            return "not_found"

    def extend_ttl(self, ttl_seconds: int) -> None:
        Sandbox.set_timeout(
            self.sandbox_id,
            int(ttl_seconds),
            request_timeout=20,
            **self.cfg.connection_kwargs,
        )

    def run(
        self,
        command: str,
        cwd: str = "/home/user/trial",
        timeout: int = 120,
        retries: int = 2,
    ) -> Tuple[int, str, str]:
        """Run a foreground command; returns (exit_code, stdout, stderr)."""
        last_err: Optional[Exception] = None
        for attempt in range(1, retries + 1):
            try:
                sbx = self._connect()
                res = sbx.commands.run(command, cwd=cwd, timeout=timeout)
                return int(res.exit_code), res.stdout or "", res.stderr or ""
            except Exception as exc:
                # CommandExitException carries exit_code/stdout/stderr for non-zero exits
                if hasattr(exc, "exit_code"):
                    return (
                        int(getattr(exc, "exit_code", 1)),
                        str(getattr(exc, "stdout", "") or ""),
                        str(getattr(exc, "stderr", "") or ""),
                    )
                last_err = exc
                if attempt < retries:
                    time.sleep(5 * attempt)
        raise RuntimeError(f"[{self.label}] run failed: {last_err}")

    def run_detached(self, command: str, log_path: str, cwd: str = "/home/user/trial", retries: int = 3) -> int:
        """Launch a long-running command detached from envd via setsid nohup + background=True."""
        wrapped = (
            f"mkdir -p {shlex.quote(cwd)} {shlex.quote(os.path.dirname(log_path))} && "
            f"cd {shlex.quote(cwd)} && "
            f"setsid nohup bash -c {shlex.quote(command)} > {shlex.quote(log_path)} 2>&1 < /dev/null & "
            f"sleep 0.3"
        )
        last_err: Optional[Exception] = None
        for attempt in range(1, retries + 1):
            try:
                sbx = self._connect()
                handle = sbx.commands.run(wrapped, cwd="/tmp", timeout=60, background=True)
                return int(getattr(handle, "pid", 0) or 0)
            except Exception as exc:
                last_err = exc
                if attempt < retries:
                    time.sleep(5 * attempt)
        raise RuntimeError(f"[{self.label}] run_detached failed: {last_err}")

    def write_bytes(self, remote_path: str, data: bytes, retries: int = 3) -> None:
        last_err: Optional[Exception] = None
        for attempt in range(1, retries + 1):
            try:
                sbx = self._connect()
                sbx.files.write(remote_path, data, request_timeout=300)
                return
            except Exception as exc:
                last_err = exc
                if attempt < retries:
                    time.sleep(6 * attempt)
        raise RuntimeError(f"[{self.label}] write_bytes({remote_path}) failed: {last_err}")

    def read_bytes(self, remote_path: str, retries: int = 3) -> bytes:
        last_err: Optional[Exception] = None
        for attempt in range(1, retries + 1):
            try:
                sbx = self._connect()
                return bytes(sbx.files.read(remote_path, format="bytes", request_timeout=300))
            except Exception as exc:
                last_err = exc
                if attempt < retries:
                    time.sleep(6 * attempt)
        raise RuntimeError(f"[{self.label}] read_bytes({remote_path}) failed: {last_err}")

    def _remote_size(self, remote_path: str) -> Optional[int]:
        rc, out, _ = self.run(f"stat -c %s {shlex.quote(remote_path)} 2>/dev/null || echo -1", cwd="/tmp", timeout=30)
        if rc == 0:
            for line in out.splitlines():
                line = line.strip()
                if line.isdigit():
                    return int(line)
        return None

    def upload_file(
        self,
        local_path: Path,
        remote_path: str,
        chunk_mb: int = 4,
        parallel: int = 6,
    ) -> None:
        """Upload a file of arbitrary size with parallel chunking and byte-length verification."""
        local_path = Path(local_path)
        size = local_path.stat().st_size
        remote_dir = os.path.dirname(remote_path) or "/tmp"
        self.run(f"mkdir -p {shlex.quote(remote_dir)}", cwd="/tmp", timeout=30)

        if size < 8 * 1024 * 1024:
            payload = local_path.read_bytes()
            for attempt in range(1, 4):
                self.write_bytes(remote_path, payload, retries=2)
                if self._remote_size(remote_path) == size:
                    return
                time.sleep(8 * attempt)
            raise RuntimeError(f"[{self.label}] upload size mismatch for {remote_path}")

        chunk_bytes = chunk_mb * 1024 * 1024
        self.run(
            f"rm -f {shlex.quote(remote_path)} {shlex.quote(remote_path)}.tmp {shlex.quote(remote_path)}.part.*",
            cwd="/tmp",
            timeout=60,
        )

        parts: list[Tuple[int, str, bytes]] = []
        with local_path.open("rb") as fh:
            idx = 0
            while True:
                buf = fh.read(chunk_bytes)
                if not buf:
                    break
                parts.append((idx, f"{remote_path}.part.{idx:04d}", buf))
                idx += 1

        def _push_part(item: Tuple[int, str, bytes]) -> None:
            _, rpart, buf = item
            for attempt in range(1, 4):
                try:
                    self.write_bytes(rpart, buf, retries=2)
                    if self._remote_size(rpart) == len(buf):
                        return
                except Exception:
                    if attempt == 3:
                        raise
                time.sleep(5 * attempt)
            raise RuntimeError(f"[{self.label}] failed part {rpart}")

        with concurrent.futures.ThreadPoolExecutor(max_workers=parallel) as pool:
            futs = [pool.submit(_push_part, p) for p in parts]
            for fut in concurrent.futures.as_completed(futs):
                fut.result()

        rc, out, err = self.run(
            f"cat {shlex.quote(remote_path)}.part.* > {shlex.quote(remote_path)}.tmp && "
            f"rm -f {shlex.quote(remote_path)}.part.* && "
            f"mv -f {shlex.quote(remote_path)}.tmp {shlex.quote(remote_path)} && "
            f"stat -c %s {shlex.quote(remote_path)}",
            cwd="/tmp",
            timeout=240,
        )
        if rc != 0 or self._remote_size(remote_path) != size:
            raise RuntimeError(f"[{self.label}] reassembly failed for {remote_path}: rc={rc} {out} {err}")

    def download_file(
        self,
        remote_path: str,
        local_path: Path,
        chunk_mb: int = 4,
        parallel: int = 6,
    ) -> None:
        """Download a file of arbitrary size with parallel chunking and byte verification."""
        local_path = Path(local_path)
        local_path.parent.mkdir(parents=True, exist_ok=True)
        total = self._remote_size(remote_path)
        if total is None:
            raise FileNotFoundError(f"[{self.label}] remote file missing: {remote_path}")

        if total < 8 * 1024 * 1024:
            for attempt in range(1, 4):
                data = self.read_bytes(remote_path, retries=2)
                if len(data) == total:
                    tmp = local_path.with_suffix(local_path.suffix + ".tmp")
                    tmp.write_bytes(data)
                    os.replace(tmp, local_path)
                    return
                time.sleep(6 * attempt)
            raise RuntimeError(f"[{self.label}] download size mismatch for {remote_path}")

        rc, out, err = self.run(
            f"rm -f {shlex.quote(remote_path)}.part.* && "
            f"split -b {chunk_mb}m -d -a 4 {shlex.quote(remote_path)} {shlex.quote(remote_path)}.part. && "
            f"stat -c '%s %n' {shlex.quote(remote_path)}.part.*",
            cwd="/tmp",
            timeout=300,
        )
        if rc != 0:
            raise RuntimeError(f"[{self.label}] remote split failed: {out} {err}")

        parts: list[Tuple[int, str]] = []
        for line in out.splitlines():
            segs = line.strip().split(" ", 1)
            if len(segs) == 2 and segs[0].isdigit():
                parts.append((int(segs[0]), segs[1].strip()))
        parts.sort(key=lambda x: x[1])
        if not parts:
            raise RuntimeError(f"[{self.label}] no split parts found for {remote_path}")

        def _pull_part(item: Tuple[int, str]) -> Tuple[str, bytes]:
            expected_sz, rpart = item
            for attempt in range(1, 5):
                try:
                    data = self.read_bytes(rpart, retries=2)
                    if len(data) == expected_sz:
                        return rpart, data
                except Exception:
                    if attempt == 4:
                        raise
                time.sleep(6 * attempt)
            raise RuntimeError(f"[{self.label}] part download mismatch for {rpart}")

        fetched: Dict[str, bytes] = {}
        try:
            with concurrent.futures.ThreadPoolExecutor(max_workers=parallel) as pool:
                for rpart, data in pool.map(_pull_part, parts):
                    fetched[rpart] = data
        finally:
            self.run(f"rm -f {shlex.quote(remote_path)}.part.*", cwd="/tmp", timeout=60)

        tmp = local_path.with_suffix(local_path.suffix + ".tmp")
        written = 0
        with tmp.open("wb") as fh:
            for _, rpart in parts:
                buf = fetched[rpart]
                fh.write(buf)
                written += len(buf)
        if written != total:
            tmp.unlink(missing_ok=True)
            raise RuntimeError(f"[{self.label}] assembled size {written} != expected {total}")
        os.replace(tmp, local_path)

    def kill(self) -> bool:
        """Delete the sandbox and verify HTTP 404 via the control plane."""
        with self._lock:
            if self._closed:
                return True
            self._closed = True
        try:
            Sandbox.kill(self.sandbox_id, request_timeout=20, **self.cfg.connection_kwargs)
        except SandboxNotFoundException:
            return True
        except Exception:
            pass
        deadline = time.monotonic() + 45
        while time.monotonic() < deadline:
            try:
                Sandbox.get_info(self.sandbox_id, request_timeout=10, **self.cfg.connection_kwargs)
                time.sleep(1.5)
            except SandboxNotFoundException:
                return True
            except Exception:
                time.sleep(2.0)
        return False

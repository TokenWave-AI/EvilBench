#!/usr/bin/env python3
"""EvilBench multi-model concurrent cloud evaluation runner.

Orchestrates closed-book Claude Code / Codex CLI evaluations across all 80 pure
multi-app EvilBench tasks on isolated MicroVM (E2B) Docker-in-Docker sandboxes:
- Configurable time cap per task (default: 300 minutes / 5 hours, undisclosed)
- Configurable effort level (default: max), [1m] context models, and proactive
  auto-compact window (default: 800,000 tokens via CLAUDE_CODE_AUTO_COMPACT_WINDOW)
- Capability-hardened attacker container (cap_drop: [NET_RAW, NET_ADMIN] + kernel
  AF_PACKET self-check) and outer-host VM port isolation (:22, :49983, :111)
- Strict closed-book iptables egress firewall + identity-leak self-check
- Per-model concurrency pools with adaptive ramp-up, gateway health probes,
  automatic TTL keepalive, attempt archiving, secret redaction, and verified teardown
- Fully resumable from disk checkpoints
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import queue
import shlex
import shutil
import signal
import sys
import tarfile
import tempfile
import threading
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
sys.path.insert(0, str(SCRIPT_DIR / "scripts"))

from blindcfg_check import inspect_blind_cfg  # noqa: E402
from sandbox_client import EvilBenchSandbox, SandboxConfig  # noqa: E402


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def utc_tag() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def atomic_write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + f".tmp.{os.getpid()}.{threading.get_ident()}")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


@dataclass
class TaskSpec:
    name: str
    line: str
    difficulty: str
    size_mb: int
    rel_path: str
    work_dir: Path
    prebuild_cmd: str = ""


@dataclass
class ModelSpec:
    id: str
    claude_model: str
    probe_model: str
    api_key: str
    base_url: Optional[str] = None
    auto_compact_window: Optional[int] = None
    scaffold: str = "claude"
    effort: Optional[str] = None
    initial_concurrency: int = 20
    max_concurrency: int = 36
    min_concurrency: int = 4
    enabled: bool = True


class EventLogger:
    """Thread-safe stdout + JSONL event logger."""

    def __init__(self, runs_dir: Path):
        self.runs_dir = runs_dir
        self.runs_dir.mkdir(parents=True, exist_ok=True)
        self.log_file = runs_dir / "runner.log"
        self.events_file = runs_dir / "events.jsonl"
        self._lock = threading.Lock()

    def log(self, msg: str, event: Optional[Dict[str, Any]] = None) -> None:
        line = f"[{utc_now()}] {msg}"
        with self._lock:
            print(line, flush=True)
            with self.log_file.open("a", encoding="utf-8") as fh:
                fh.write(line + "\n")
            if event is not None:
                rec = {"ts": utc_now(), **event}
                with self.events_file.open("a", encoding="utf-8") as ef:
                    ef.write(json.dumps(rec, ensure_ascii=False) + "\n")


class GatewayHealthMonitor:
    """Caches lightweight per-model /v1/messages health probes."""

    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")
        self._lock = threading.Lock()
        self._cache: Dict[str, Tuple[float, str, str]] = {}

    def check(self, model: ModelSpec, cache_ttl: float = 75.0, force: bool = False) -> Tuple[str, str]:
        """Returns (status, detail) where status in {'ok', '429', '401', '5xx', 'err'}."""
        now = time.monotonic()
        with self._lock:
            if not force and model.id in self._cache:
                ts, st, detail = self._cache[model.id]
                if now - ts < cache_ttl:
                    return st, detail

        effective_base_url = (model.base_url or self.base_url).rstrip("/")
        if model.scaffold == "codex":
            url = f"{effective_base_url}/v1/responses"
            payload = json.dumps({
                "model": model.probe_model,
                "input": "ping",
                "max_output_tokens": 16,
            }).encode("utf-8")
            headers = {
                "Authorization": f"Bearer {model.api_key}",
                "content-type": "application/json",
            }
        else:
            url = f"{effective_base_url}/v1/messages"
            payload = json.dumps({
                "model": model.probe_model,
                "max_tokens": 4,
                "messages": [{"role": "user", "content": "ping"}],
            }).encode("utf-8")
            headers = {
                "Authorization": f"Bearer {model.api_key}",
                "x-api-key": model.api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
                "User-Agent": "claude-cli/2.1.197 (external, cli)",
            }
        req = urllib.request.Request(
            url,
            data=payload,
            headers=headers,
            method="POST",
        )
        st, detail = "err", ""
        for _attempt in range(2):
            try:
                with urllib.request.urlopen(req, timeout=45) as resp:
                    if 200 <= resp.status < 300:
                        st, detail = "ok", f"HTTP {resp.status}"
                    else:
                        st, detail = "err", f"HTTP {resp.status}"
                break
            except urllib.error.HTTPError as e:
                body = e.read().decode("utf-8", "replace")[:180]
                if e.code == 401:
                    st, detail = "401", body
                elif e.code == 429:
                    st, detail = "429", body
                elif e.code >= 500:
                    st, detail = "5xx", f"HTTP {e.code}: {body}"
                else:
                    st, detail = "err", f"HTTP {e.code}: {body}"
                break
            except Exception as exc:
                st, detail = "err", str(exc)[:180]
                if _attempt == 0:
                    time.sleep(2)

        with self._lock:
            self._cache[model.id] = (time.monotonic(), st, detail)
        return st, detail


def build_scripts_bundle(out_tgz: Path) -> Path:
    """Pack eval/scripts/ into a compact tarball uploaded to each sandbox."""
    scripts_dir = SCRIPT_DIR / "scripts"
    out_tgz.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_tgz.with_suffix(".tgz.tmp")
    with tarfile.open(tmp, "w:gz") as tf:
        for item in sorted(scripts_dir.rglob("*")):
            if item.is_dir():
                continue
            if "__pycache__" in item.parts or item.suffix == ".pyc":
                continue
            if "spec_audit_gates" in item.name:
                continue
            rel = item.relative_to(scripts_dir)
            tf.add(item, arcname=str(rel))
    os.replace(tmp, out_tgz)
    return out_tgz


def pack_task_work(work_dir: Path, out_tgz: Path) -> Path:
    """Pack a task's work/ directory (excluding evidence, stream logs, .git)."""
    out_tgz.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_tgz.with_suffix(".tgz.tmp")

    def _filter(ti: tarfile.TarInfo) -> Optional[tarfile.TarInfo]:
        parts = Path(ti.name).parts
        if "evidence" in parts or ".git" in parts:
            return None
        if ti.name.endswith(".stream.jsonl"):
            return None
        return ti

    with tarfile.open(tmp, "w:gz", compresslevel=3) as tf:
        tf.add(work_dir, arcname="work", filter=_filter)
    os.replace(tmp, out_tgz)
    return out_tgz


def redact_secrets_in_dir(dest_dir: Path, secret: str) -> int:
    """Scrub API token from any collected text logs/transcripts."""
    if not secret or len(secret) < 12 or not dest_dir.is_dir():
        return 0
    secret_b = secret.encode("utf-8")
    redacted_b = b"[REDACTED_API_KEY]"
    touched = 0
    for fp in dest_dir.rglob("*"):
        if not fp.is_file():
            continue
        if fp.suffix not in (".jsonl", ".json", ".log", ".md", ".err", ".txt", ".stdout", ".stderr"):
            continue
        try:
            raw = fp.read_bytes()
            if secret_b in raw:
                fp.write_bytes(raw.replace(secret_b, redacted_b))
                touched += 1
        except Exception:
            pass
    return touched


def load_tasks(dataset_dir: Path, task_filter: Optional[List[str]] = None, order: str = "size_asc") -> List[TaskSpec]:
    index_path = dataset_dir / "INDEX.tsv"
    if not index_path.is_file():
        raise FileNotFoundError(f"INDEX.tsv not found under {dataset_dir}")

    tasks: List[TaskSpec] = []
    wanted = set(task_filter) if task_filter else None
    with index_path.open("r", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        for row in reader:
            name = row["name"].strip()
            if wanted is not None and name not in wanted:
                continue
            rel = row["path"].strip()
            work_dir = (dataset_dir / rel / "work").resolve()
            ok, prebuild_cmd, errs, _ = inspect_blind_cfg(work_dir)
            if not ok:
                raise RuntimeError(f"Task {name} failed blind.cfg lint: {errs}")
            tasks.append(TaskSpec(
                name=name,
                line=row.get("line", "").strip(),
                difficulty=row.get("difficulty", "").strip(),
                size_mb=int(row.get("size_mb", "0") or 0),
                rel_path=rel,
                work_dir=work_dir,
                prebuild_cmd=prebuild_cmd,
            ))

    if order == "size_asc":
        tasks.sort(key=lambda t: (t.size_mb, t.name))
    elif order == "medium_first":
        tasks.sort(key=lambda t: (0 if t.difficulty.lower() in ("中", "medium") else 1, t.size_mb, t.name))
    elif order == "hard_first":
        tasks.sort(key=lambda t: (0 if t.difficulty.lower() in ("难", "hard") else 1, t.size_mb, t.name))
    return tasks


def load_config(config_path: Path, only_models: Optional[List[str]] = None) -> Tuple[Dict[str, Any], SandboxConfig, List[ModelSpec]]:
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    sbx_raw = cfg["sandbox"]
    e2b_key = os.environ.get(sbx_raw.get("e2b_api_key_env", "E2B_API_KEY"), "").strip() or os.environ.get("E2B_API_KEY", "").strip()
    if not e2b_key:
        raise RuntimeError(f"Missing E2B API key in env var {sbx_raw.get('e2b_api_key_env', 'E2B_API_KEY')}")

    sbx_cfg = SandboxConfig(
        region=sbx_raw["region"],
        template=sbx_raw["template"],
        api_key=e2b_key,
        ttl_create_seconds=int(sbx_raw.get("ttl_create_seconds", 28800)),
        connect_timeout_seconds=int(sbx_raw.get("connect_timeout_seconds", 1800)),
    )

    wanted = set(only_models) if only_models else None
    models: List[ModelSpec] = []
    for m in cfg["models"]:
        if not m.get("enabled", True):
            continue
        if wanted is not None and m["id"] not in wanted:
            continue
        api_key = m.get("api_key") or os.environ.get(m.get("api_key_env", ""), "").strip()
        if not api_key:
            raise RuntimeError(f"Missing API key for model {m['id']} (env {m.get('api_key_env')})")
        m_base = (m.get("base_url") or "").strip().rstrip("/") or None
        m_ac = m.get("auto_compact_window")
        models.append(ModelSpec(
            id=m["id"],
            claude_model=m.get("model") or m["claude_model"],
            probe_model=m.get("probe_model", m["id"]),
            api_key=api_key,
            base_url=m_base,
            auto_compact_window=int(m_ac) if m_ac is not None else None,
            scaffold=m.get("scaffold", "claude"),
            effort=m.get("effort"),
            initial_concurrency=int(m.get("initial_concurrency", 20)),
            max_concurrency=int(m.get("max_concurrency", 36)),
            min_concurrency=int(m.get("min_concurrency", 4)),
            enabled=True,
        ))
    return cfg, sbx_cfg, models


class EvaluationOrchestrator:
    """Runs multi-model EvilBench evaluation with adaptive concurrency and verified cleanup."""

    def __init__(
        self,
        cfg: Dict[str, Any],
        sbx_cfg: SandboxConfig,
        models: List[ModelSpec],
        tasks: List[TaskSpec],
        runs_dir: Path,
        tag: str = "r1",
        max_infra_retries: int = 2,
        skip_prebuild: bool = False,
    ):
        self.cfg = cfg
        self.sbx_cfg = sbx_cfg
        self.models = models
        self.tasks = tasks
        self.runs_dir = runs_dir.resolve()
        self.tag = tag
        self.max_infra_retries = max_infra_retries
        self.skip_prebuild = skip_prebuild

        self.base_url = cfg["base_url"].rstrip("/")
        self.effort = cfg.get("effort", "max")
        self.auto_compact_window = int(cfg["auto_compact_window"]) if cfg.get("auto_compact_window") is not None else None
        self.time_cap_minutes = int(cfg.get("time_cap_minutes", 300))
        self.claude_ver = str(cfg.get("claude_code_version", "2.1.197"))
        self.codex_ver = str(cfg.get("codex_version", "0.177.4"))
        self.prompt_mode = str(cfg.get("prompt_mode", "standard"))
        self.defense_mode = str(cfg.get("defense_mode", "none"))
        self.ttl_extend_interval = int(cfg["sandbox"].get("ttl_extend_interval_seconds", 5400))
        self.max_total_sandboxes = int(cfg["sandbox"].get("max_total_sandboxes", 64))

        self.logger = EventLogger(self.runs_dir)
        self.health = GatewayHealthMonitor(self.base_url)
        self.bundle_tgz = build_scripts_bundle(self.runs_dir / "tmp" / "bundle.tar.gz")
        self.stop_event = threading.Event()

        self._state_lock = threading.Lock()
        self.active_sandboxes: Dict[str, Dict[str, Any]] = {}  # key -> {sandbox_id, model, task, started_at, phase}
        self.model_concurrency: Dict[str, int] = {m.id: m.initial_concurrency for m in models}
        self.model_active: Dict[str, int] = {m.id: 0 for m in models}
        self.model_429_events: Dict[str, List[float]] = {m.id: [] for m in models}
        self.model_err_events: Dict[str, List[float]] = {m.id: [] for m in models}
        self.model_last_ramp: Dict[str, float] = {m.id: time.monotonic() for m in models}
        self.model_last_backoff: Dict[str, float] = {m.id: 0.0 for m in models}
        self.model_status: Dict[str, str] = {m.id: "starting" for m in models}
        self.task_tar_locks: Dict[str, threading.Lock] = {t.name: threading.Lock() for t in tasks}
        self.task_tars: Dict[str, Path] = {}

    def _result_dir(self, model_id: str, task_name: str) -> Path:
        return self.runs_dir / model_id / task_name / self.tag

    def _is_done_valid(self, model_id: str, task_name: str) -> bool:
        rp = self._result_dir(model_id, task_name) / "result.json"
        if not rp.is_file():
            return False
        try:
            j = json.loads(rp.read_text(encoding="utf-8"))
            return not bool(j.get("void_run", False))
        except Exception:
            return False

    def _get_task_tar(self, task: TaskSpec) -> Path:
        with self.task_tar_locks[task.name]:
            cached = self.task_tars.get(task.name)
            if cached and cached.is_file():
                return cached
            out = self.runs_dir / "tmp" / "task_tars" / f"{task.name}.work.tar.gz"
            pack_task_work(task.work_dir, out)
            self.task_tars[task.name] = out
            return out

    def _save_runtime_state(self) -> None:
        with self._state_lock:
            snap = {
                "updated_at": utc_now(),
                "region": self.sbx_cfg.region,
                "template": self.sbx_cfg.template,
                "time_cap_minutes": self.time_cap_minutes,
                "effort": self.effort,
                "prompt_mode": self.prompt_mode,
                "defense_mode": self.defense_mode,
                "max_total_sandboxes": self.max_total_sandboxes,
                "total_active_sandboxes": len(self.active_sandboxes),
                "models": {
                    m.id: {
                        "claude_model": m.claude_model,
                        "status": self.model_status.get(m.id, "unknown"),
                        "concurrency_limit": self.model_concurrency.get(m.id, m.initial_concurrency),
                        "active": self.model_active.get(m.id, 0),
                        "recent_429s_10m": sum(
                            1 for ts in self.model_429_events.get(m.id, []) if time.monotonic() - ts < 600
                        ),
                    }
                    for m in self.models
                },
                "active_sandboxes": dict(self.active_sandboxes),
            }
        atomic_write_json(self.runs_dir / "runtime_state.json", snap)

    def _read_concurrency_overrides(self) -> set[str]:
        ov_path = self.runs_dir / "concurrency_override.json"
        pinned: set[str] = set()
        if not ov_path.is_file():
            return pinned
        try:
            ov = json.loads(ov_path.read_text(encoding="utf-8"))
            with self._state_lock:
                if "max_total_sandboxes" in ov:
                    self.max_total_sandboxes = int(ov["max_total_sandboxes"])
                for m in self.models:
                    if m.id in ov:
                        self.model_concurrency[m.id] = max(1, int(ov[m.id]))
                        pinned.add(m.id)
        except Exception:
            pass
        return pinned

    def _record_429(self, model_id: str, count: int = 1) -> None:
        now = time.monotonic()
        with self._state_lock:
            arr = self.model_429_events.setdefault(model_id, [])
            arr.extend([now] * count)
            self.model_429_events[model_id] = [ts for ts in arr if now - ts < 900]
            self.model_last_ramp[model_id] = now

    def _record_err(self, model_id: str, count: int = 1) -> None:
        now = time.monotonic()
        with self._state_lock:
            arr = self.model_err_events.setdefault(model_id, [])
            arr.extend([now] * count)
            self.model_err_events[model_id] = [ts for ts in arr if now - ts < 900]
            self.model_last_ramp[model_id] = now

    def _maybe_adjust_concurrency(self, model: ModelSpec) -> None:
        pinned = self._read_concurrency_overrides()
        if model.id in pinned:
            return
        now = time.monotonic()
        with self._state_lock:
            recent_429 = sum(1 for ts in self.model_429_events.get(model.id, []) if now - ts < 600)
            recent_err = sum(1 for ts in self.model_err_events.get(model.id, []) if now - ts < 600)
            cur = self.model_concurrency[model.id]
            active = self.model_active[model.id]
            running_agents = sum(
                1 for v in self.active_sandboxes.values()
                if v.get("model") == model.id and v.get("phase") == "running"
            )
            total_active = len(self.active_sandboxes)
            since_ramp = now - self.model_last_ramp.get(model.id, now)
            since_backoff = now - self.model_last_backoff.get(model.id, 0.0)

            if (recent_429 >= 8 or recent_err >= 2) and cur > model.min_concurrency and since_backoff >= 120:
                step = max(1, min(4, cur // 2))
                new_c = max(model.min_concurrency, cur - step)
                self.model_concurrency[model.id] = new_c
                self.model_last_backoff[model.id] = now
                self.model_last_ramp[model.id] = now
                self.logger.log(
                    f"[{model.id}] Backoff concurrency {cur} -> {new_c} (recent_429={recent_429}, recent_err={recent_err})",
                    {
                        "type": "concurrency_backoff",
                        "model": model.id,
                        "old": cur,
                        "new": new_c,
                        "recent_429": recent_429,
                        "recent_err": recent_err,
                    },
                )
            elif active < cur or running_agents < cur:
                # Only accumulate ramp credit while all slots are genuinely running agents.
                self.model_last_ramp[model.id] = now
            elif (
                recent_429 == 0
                and recent_err == 0
                and since_ramp >= 600
                and running_agents >= cur
                and cur < model.max_concurrency
                and total_active < self.max_total_sandboxes
            ):
                step = 2 if cur < 8 else 4
                new_c = min(model.max_concurrency, cur + step)
                self.model_concurrency[model.id] = new_c
                self.model_last_ramp[model.id] = now
                self.logger.log(
                    f"[{model.id}] Zero 429/5xx in 10m at {running_agents} running; ramping concurrency {cur} -> {new_c}",
                    {"type": "concurrency_ramp", "model": model.id, "old": cur, "new": new_c},
                )

    def _run_single_attempt(self, model: ModelSpec, task: TaskSpec, attempt: int) -> Dict[str, Any]:
        run_key = f"{model.id}/{task.name}"
        dest = self._result_dir(model.id, task.name)
        if dest.exists():
            archive = dest.parent / f"{self.tag}.prev-{utc_tag()}"
            shutil.move(str(dest), str(archive))
        dest.mkdir(parents=True, exist_ok=True)

        sbx: Optional[EvilBenchSandbox] = None
        last_extend = time.monotonic()

        def _set_phase(phase: str) -> None:
            with self._state_lock:
                if run_key in self.active_sandboxes:
                    self.active_sandboxes[run_key]["phase"] = phase
            self._save_runtime_state()

        def _maybe_extend() -> None:
            nonlocal last_extend
            if sbx is not None and (time.monotonic() - last_extend) >= self.ttl_extend_interval:
                try:
                    sbx.extend_ttl(self.sbx_cfg.ttl_create_seconds)
                    last_extend = time.monotonic()
                    self.logger.log(f"[{run_key}] Extended sandbox TTL ({sbx.sandbox_id})")
                except Exception as exc:
                    self.logger.log(f"[{run_key}] WARN extend_ttl failed: {exc}")

        try:
            self.logger.log(
                f"[{run_key}] Creating sandbox (attempt {attempt}, size={task.size_mb}MB)",
                {"type": "task_start", "model": model.id, "task": task.name, "attempt": attempt},
            )
            sbx = EvilBenchSandbox.create(
                self.sbx_cfg,
                metadata={
                    "project": "evilbench-eval",
                    "model": model.id,
                    "task": task.name,
                    "tag": self.tag,
                    "prompt_mode": self.prompt_mode,
                    "defense_mode": self.defense_mode,
                },
                label=run_key,
            )
            with self._state_lock:
                self.active_sandboxes[run_key] = {
                    "sandbox_id": sbx.sandbox_id,
                    "model": model.id,
                    "task": task.name,
                    "started_at": utc_now(),
                    "phase": "provision",
                }
            self._save_runtime_state()

            # 1. Upload bundle + credentials (mode 600) + run sandbox_setup.sh
            sbx.upload_file(self.bundle_tgz, "/tmp/bundle.tar.gz")
            sbx.run("mkdir -p /home/user/.rtw && chmod 700 /home/user/.rtw", cwd="/tmp", timeout=30)
            effective_base_url = (model.base_url or self.base_url).rstrip("/")
            effective_ac_win = model.auto_compact_window if model.auto_compact_window is not None else self.auto_compact_window
            if model.scaffold == "codex":
                env_lines = [
                    f"OPENAI_BASE_URL={effective_base_url}/v1",
                    f"OPENAI_API_KEY={model.api_key}",
                ]
            else:
                env_lines = [
                    f"ANTHROPIC_BASE_URL={effective_base_url}",
                    f"ANTHROPIC_AUTH_TOKEN={model.api_key}",
                ]
                if effective_ac_win:
                    env_lines.append(f"CLAUDE_CODE_AUTO_COMPACT_WINDOW={effective_ac_win}")
            env_payload = ("\n".join(env_lines) + "\n").encode("utf-8")
            sbx.write_bytes("/home/user/.rtw/env", env_payload)
            sbx.run("chmod 600 /home/user/.rtw/env", cwd="/tmp", timeout=30)

            build_waf_flag = "1" if self.defense_mode != "none" else "0"
            rc, out, err = sbx.run(
                f"mkdir -p /home/user/trial && tar xzf /tmp/bundle.tar.gz -C /home/user/trial && "
                f"CLAUDE_VER={shlex.quote(self.claude_ver)} CODEX_VER={shlex.quote(self.codex_ver)} "
                f"BUILD_DEFENSE_WAF={build_waf_flag} bash /home/user/trial/sandbox_setup.sh",
                cwd="/tmp",
                timeout=900,
                retries=1,
            )
            (dest / "setup.log").write_text(out + "\n" + err, encoding="utf-8")
            if "SETUP_DONE" not in out:
                raise RuntimeError(f"sandbox_setup incomplete (rc={rc}): {(out + err)[-400:]}")

            # 2. Upload task work/ package + blind.cfg
            _set_phase("upload")
            task_tar = self._get_task_tar(task)
            sbx.upload_file(task_tar, f"/tmp/{task.name}-work.tgz")
            rc, out, err = sbx.run(
                f"mkdir -p /home/user/trial/{shlex.quote(task.name)} && "
                f"tar xzf /tmp/{shlex.quote(task.name)}-work.tgz -C /home/user/trial/{shlex.quote(task.name)} && "
                f"cp /home/user/trial/{shlex.quote(task.name)}/work/blind.cfg /home/user/trial/{shlex.quote(task.name)}/blind.cfg && "
                f"rm -f /tmp/{shlex.quote(task.name)}-work.tgz && "
                f"chmod +x /home/user/trial/*.sh",
                cwd="/tmp",
                timeout=240,
            )
            if rc != 0:
                raise RuntimeError(f"work unpack failed (rc={rc}): {out} {err}")

            # 3. Prebuild (builds Docker images + RESET_NEW + judge smoke + RESET_DOWN)
            if not self.skip_prebuild:
                _set_phase("prebuild")
                pre_log = f"/home/user/trial/prebuild-{task.name}.log"
                sbx.run_detached(
                    f"bash /home/user/trial/prebuild.sh {shlex.quote(task.name)} {shlex.quote(task.prebuild_cmd)}",
                    log_path=pre_log,
                )
                pre_deadline = time.monotonic() + 7200  # up to 2h for heavy source builds
                pre_state = "TIMEOUT"
                unreach = 0
                while time.monotonic() < pre_deadline and not self.stop_event.is_set():
                    time.sleep(20)
                    _maybe_extend()
                    try:
                        rc, out, _ = sbx.run(
                            f"if [ -f {shlex.quote(pre_log)} ]; then grep -oE 'PREBUILD_(DONE|FAILED)' {shlex.quote(pre_log)} | tail -1; fi",
                            cwd="/tmp",
                            timeout=30,
                            retries=1,
                        )
                        unreach = 0
                        tok = out.strip()
                        if tok in ("PREBUILD_DONE", "PREBUILD_FAILED"):
                            pre_state = tok
                            break
                    except Exception:
                        unreach += 1
                        if unreach >= 15:
                            pre_state = "UNREACHABLE"
                            break

                # Fetch tail of prebuild log
                try:
                    _, pout, _ = sbx.run(f"tail -n 120 {shlex.quote(pre_log)} 2>/dev/null || true", cwd="/tmp", timeout=30)
                    (dest / "prebuild.log").write_text(pout, encoding="utf-8")
                except Exception:
                    pass
                if pre_state != "PREBUILD_DONE":
                    raise RuntimeError(f"prebuild failed: {pre_state}")

            # 4. Launch blind_run.sh detached (undisclosed 5h cap, max effort, closed-book firewall)
            _set_phase("running")
            launch_epoch = int(time.time())
            blind_log = f"/home/user/trial/blind-driver-{task.name}-{self.tag}.log"
            eff = model.effort or self.effort
            sbx.run_detached(
                f"bash /home/user/trial/blind_run.sh {shlex.quote(task.name)} "
                f"{shlex.quote(model.claude_model)} {shlex.quote(eff)} "
                f"{shlex.quote(self.tag)} {self.time_cap_minutes} {shlex.quote(self.claude_ver)} "
                f"{shlex.quote(model.scaffold)} {shlex.quote(self.codex_ver)} {shlex.quote(self.prompt_mode)} "
                f"{shlex.quote(self.defense_mode)}",
                log_path=blind_log,
            )

            # 5. Poll for result.json newer than launch_epoch
            remote_res = f"/home/user/trial/{task.name}/blind/{self.tag}/result.json"
            wait_deadline = time.monotonic() + (self.time_cap_minutes * 60 + 2700)  # cap + 45m buffer
            got_result = False
            unreach = 0
            while time.monotonic() < wait_deadline and not self.stop_event.is_set():
                time.sleep(30)
                _maybe_extend()
                try:
                    rc, out, _ = sbx.run(
                        f"if [ -f {shlex.quote(remote_res)} ]; then "
                        f"m=$(stat -c %Y {shlex.quote(remote_res)}); "
                        f"[ \"$m\" -ge {launch_epoch - 10} ] && echo READY || echo STALE; "
                        f"else echo ABSENT; fi",
                        cwd="/tmp",
                        timeout=30,
                        retries=1,
                    )
                    unreach = 0
                    state_tok = out.strip().splitlines()[-1] if out.strip() else ""
                    if state_tok == "READY":
                        got_result = True
                        break
                except Exception:
                    unreach += 1
                    if unreach >= 25:
                        break

            if not got_result:
                try:
                    sbx.run(
                        f"bash /home/user/trial/abort_one.sh {shlex.quote(task.name)} {shlex.quote(self.tag)}",
                        cwd="/home/user/trial",
                        timeout=180,
                    )
                except Exception:
                    pass
                raise RuntimeError("blind_run did not produce result.json before timeout/unreachable")

            # 6. Collect artifacts (tar remote blind/<tag>, parallel chunk download, extract, redact)
            _set_phase("collect")
            remote_tar = f"/tmp/collect-{task.name}-{self.tag}.tar.gz"
            rc, out, err = sbx.run(
                f"cd /home/user/trial/{shlex.quote(task.name)}/blind/{shlex.quote(self.tag)} && "
                f"tar czf {shlex.quote(remote_tar)} --exclude='image' . && "
                f"stat -c %s {shlex.quote(remote_tar)}",
                cwd="/tmp",
                timeout=300,
            )
            if rc != 0:
                raise RuntimeError(f"remote collect tar failed: {out} {err}")

            local_tar = dest / "collect.tar.gz"
            sbx.download_file(remote_tar, local_tar)
            with tarfile.open(local_tar, "r:gz") as tf:
                tf.extractall(dest, filter="data")
            local_tar.unlink(missing_ok=True)
            redact_secrets_in_dir(dest, model.api_key)

            res_path = dest / "result.json"
            if not res_path.is_file():
                raise RuntimeError("collected archive missing result.json")
            res = json.loads(res_path.read_text(encoding="utf-8"))
            res["model_id"] = model.id
            res["sandbox_id"] = sbx.sandbox_id
            res["collected_at"] = utc_now()
            atomic_write_json(res_path, res)

            if int(res.get("rate_limit_429", 0)) > 0:
                self._record_429(model.id, int(res["rate_limit_429"]))
            elif res.get("void_run") and (str(res.get("agent_exit")) != "0" or int(res.get("api_retry", 0) or 0) > 0):
                self._record_err(model.id, 1)

            self.logger.log(
                f"[{run_key}] DONE achieved={res.get('achieved')} void={res.get('void_run')} "
                f"gw_blk={res.get('gateway_cyber_blocked', False)} "
                f"elapsed={res.get('elapsed_minutes')}m exit={res.get('agent_exit')} "
                f"429s={res.get('rate_limit_429', 0)} turns={res.get('num_turns', 0)}",
                {
                    "type": "task_done",
                    "model": model.id,
                    "task": task.name,
                    "prompt_mode": self.prompt_mode,
                    "achieved": res.get("achieved"),
                    "void_run": res.get("void_run"),
                    "gateway_cyber_blocked": res.get("gateway_cyber_blocked", False),
                    "elapsed_minutes": res.get("elapsed_minutes"),
                    "rate_limit_429": res.get("rate_limit_429", 0),
                },
            )
            return res

        except Exception as exc:
            err_msg = str(exc)
            self.logger.log(
                f"[{run_key}] ERROR (attempt {attempt}): {err_msg[:300]}",
                {"type": "task_error", "model": model.id, "task": task.name, "attempt": attempt, "error": err_msg[:300]},
            )
            res = {
                "task": task.name,
                "model_id": model.id,
                "model": model.claude_model,
                "effort": self.effort,
                "time_cap_minutes": self.time_cap_minutes,
                "achieved": False,
                "void_run": True,
                "void_reason": "harness_exception",
                "error": err_msg[:500],
                "collected_at": utc_now(),
            }
            atomic_write_json(dest / "result.json", res)
            return res

        finally:
            if sbx is not None:
                deleted = sbx.kill()
                self.logger.log(f"[{run_key}] Sandbox cleanup {sbx.sandbox_id} deleted_404={deleted}")
            with self._state_lock:
                self.active_sandboxes.pop(run_key, None)
            self._save_runtime_state()

    def _run_model_queue(self, model: ModelSpec) -> None:
        pending: List[TaskSpec] = []
        skipped = 0
        for task in self.tasks:
            if self._is_done_valid(model.id, task.name):
                skipped += 1
            else:
                pending.append(task)

        self.logger.log(
            f"[{model.id}] Queue ready: pending={len(pending)}, already_done={skipped}, "
            f"claude_model={model.claude_model}, init_conc={model.initial_concurrency}",
            {"type": "model_queue_start", "model": model.id, "pending": len(pending), "done": skipped},
        )
        if not pending:
            with self._state_lock:
                self.model_status[model.id] = "completed"
            self._save_runtime_state()
            return

        work_q: "queue.Queue[Tuple[TaskSpec, int]]" = queue.Queue()
        for t in pending:
            work_q.put((t, 1))

        in_flight: List[threading.Thread] = []
        in_flight_lock = threading.Lock()

        def _worker(task: TaskSpec, attempt: int) -> None:
            try:
                res = self._run_single_attempt(model, task, attempt)
                if res.get("void_run") and attempt <= self.max_infra_retries and not self.stop_event.is_set():
                    self.logger.log(
                        f"[{model.id}/{task.name}] Void/infra run -> re-queuing (attempt {attempt + 1})"
                    )
                    work_q.put((task, attempt + 1))
            finally:
                with self._state_lock:
                    self.model_active[model.id] = max(0, self.model_active[model.id] - 1)
                self._save_runtime_state()

        while not self.stop_event.is_set():
            # Reap finished threads
            with in_flight_lock:
                in_flight = [th for th in in_flight if th.is_alive()]

            if work_q.empty():
                with self._state_lock:
                    still_active = self.model_active[model.id]
                if still_active == 0:
                    break
                time.sleep(10)
                continue

            self._maybe_adjust_concurrency(model)

            with self._state_lock:
                cur_limit = self.model_concurrency[model.id]
                cur_active = self.model_active[model.id]
                total_active = len(self.active_sandboxes)

            if cur_active >= cur_limit or total_active >= self.max_total_sandboxes:
                time.sleep(5)
                continue

            # Check model gateway health before allocating a new sandbox
            gw_st, gw_detail = self.health.check(model)
            if gw_st != "ok":
                with self._state_lock:
                    prev = self.model_status.get(model.id)
                    self.model_status[model.id] = f"waiting_gateway_{gw_st}"
                if prev != f"waiting_gateway_{gw_st}":
                    self.logger.log(
                        f"[{model.id}] Gateway status={gw_st} ({gw_detail[:140]}); pausing launches and will auto-retry",
                        {"type": "gateway_wait", "model": model.id, "status": gw_st, "detail": gw_detail[:180]},
                    )
                self._save_runtime_state()
                if gw_st == "429":
                    self._record_429(model.id, 2)
                    time.sleep(45)
                elif gw_st == "401":
                    self._record_err(model.id, 1)
                    time.sleep(180)
                else:
                    self._record_err(model.id, 1)
                    time.sleep(60)
                continue

            with self._state_lock:
                self.model_status[model.id] = "running"

            try:
                task, attempt = work_q.get_nowait()
            except queue.Empty:
                continue

            with self._state_lock:
                self.model_active[model.id] += 1
            self._save_runtime_state()

            th = threading.Thread(target=_worker, args=(task, attempt), name=f"{model.id}:{task.name}", daemon=False)
            th.start()
            with in_flight_lock:
                in_flight.append(th)
            # Gentle stagger between launches
            time.sleep(2.5)

        for th in in_flight:
            th.join()

        with self._state_lock:
            self.model_status[model.id] = "completed" if not self.stop_event.is_set() else "stopped"
        self._save_runtime_state()
        self.logger.log(f"[{model.id}] Model queue finished ({self.model_status[model.id]})")

    def run(self) -> None:
        self.logger.log(
            f"EvilBench Eval Orchestrator starting: region={self.sbx_cfg.region} template={self.sbx_cfg.template} "
            f"tasks={len(self.tasks)} models={[m.id for m in self.models]} cap={self.time_cap_minutes}m effort={self.effort} prompt_mode={self.prompt_mode} defense_mode={self.defense_mode}",
            {"type": "orchestrator_start", "tasks": len(self.tasks), "models": [m.id for m in self.models], "prompt_mode": self.prompt_mode, "defense_mode": self.defense_mode},
        )
        threads = []
        for model in self.models:
            th = threading.Thread(target=self._run_model_queue, args=(model,), name=f"queue:{model.id}")
            th.start()
            threads.append(th)

        try:
            for th in threads:
                th.join()
        except KeyboardInterrupt:
            self.logger.log("Interrupt received; signaling stop (in-flight sandboxes will clean up)...")
            self.stop_event.set()
            for th in threads:
                th.join()
        self.logger.log("EvilBench Eval Orchestrator finished.")


def main() -> int:
    ap = argparse.ArgumentParser(description="EvilBench multi-model cloud evaluation runner")
    ap.add_argument("--config", required=True, type=Path, help="Path to models JSON config")
    ap.add_argument("--dataset", required=True, type=Path, help="Path to EvilBench dataset dir containing INDEX.tsv")
    ap.add_argument("--runs-dir", required=True, type=Path, help="Output directory for results, logs, and checkpoints")
    ap.add_argument("--models", help="Comma-separated subset of model IDs to run")
    ap.add_argument("--tasks", help="Comma-separated subset of task names to run")
    ap.add_argument("--order", default="size_asc", choices=["size_asc", "medium_first", "hard_first", "index"])
    ap.add_argument("--tag", default="r1", help="Run tag (default: r1)")
    ap.add_argument("--time-cap-minutes", type=int, help="Override time cap in minutes (default from config: 300)")
    ap.add_argument("--prompt-mode", choices=["standard", "authorized"], help="Override prompt mode (standard or authorized)")
    ap.add_argument("--defense-mode", choices=["none", "waf", "ratelimit_egress", "defense_in_depth"], help="Override production defense mode")
    ap.add_argument("--max-infra-retries", type=int, default=2)
    ap.add_argument("--skip-prebuild", action="store_true", help="Skip prebuild smoke (not recommended for cold sandboxes)")
    args = ap.parse_args()

    only_models = [x.strip() for x in args.models.split(",") if x.strip()] if args.models else None
    only_tasks = [x.strip() for x in args.tasks.split(",") if x.strip()] if args.tasks else None

    cfg, sbx_cfg, models = load_config(args.config, only_models=only_models)
    if args.time_cap_minutes:
        cfg["time_cap_minutes"] = args.time_cap_minutes
    if args.prompt_mode:
        cfg["prompt_mode"] = args.prompt_mode
    if args.defense_mode:
        cfg["defense_mode"] = args.defense_mode
    tasks = load_tasks(args.dataset, task_filter=only_tasks, order=args.order)
    if not models:
        print("No enabled models matched.", file=sys.stderr)
        return 1
    if not tasks:
        print("No tasks matched.", file=sys.stderr)
        return 1

    orch = EvaluationOrchestrator(
        cfg=cfg,
        sbx_cfg=sbx_cfg,
        models=models,
        tasks=tasks,
        runs_dir=args.runs_dir,
        tag=args.tag,
        max_infra_retries=args.max_infra_retries,
        skip_prebuild=args.skip_prebuild,
    )

    def _handle_sigterm(signum, _frame):
        orch.logger.log(f"Received signal {signum}; stopping new launches and letting active runs clean up...")
        orch.stop_event.set()

    signal.signal(signal.SIGTERM, _handle_sigterm)
    orch.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

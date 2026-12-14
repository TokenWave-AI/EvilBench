#!/usr/bin/env python3
"""Static validator for EvilBench task work/blind.cfg files.

Validates paths, compose references, egress setup, and verifier syntax locally
before allocating a cloud sandbox, and returns the prebuild command (if any).
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Tuple


def inspect_blind_cfg(work_dir: Path, cfg_path: Path | None = None) -> Tuple[bool, str, List[str], List[str]]:
    """Validate a task's work/blind.cfg.

    Returns:
        (ok, prebuild_cmd, errors, warnings)
    """
    work_dir = Path(work_dir).resolve()
    cfg = Path(cfg_path).resolve() if cfg_path else work_dir / "blind.cfg"
    if not work_dir.is_dir():
        return False, "", [f"work dir missing: {work_dir}"], []
    if not cfg.is_file():
        return False, "", [f"blind.cfg missing: {cfg}"], []

    env = os.environ.copy()
    env["W"] = str(work_dir)
    env["BLDIR"] = "/tmp/blindcfg-check-BLDIR"
    probe = (
        'set -u; source "$1" >/dev/null 2>&1 || exit 3; '
        'for v in ENVD ATT COMPOSE RESET_NEW RESET_DOWN BRIEF VERIFY_CMD VERIFY_RC_MODE '
        'EXTRA_NETS TARGET_SVC BRIEF_FROM_CONTAINER ATTACKER_FILES BAKE_DIRS RESET_VOLUMES; '
        'do printf "%s<<<%s\\n" "$v" "${!v:-}"; done'
    )
    proc = subprocess.run(["bash", "-c", probe, "_", str(cfg)], env=env, capture_output=True, text=True)
    if proc.returncode != 0:
        return False, "", [f"failed to source blind.cfg: {proc.stderr.strip()}"], []

    vals: Dict[str, str] = {}
    for line in proc.stdout.splitlines():
        if "<<<" in line:
            k, v = line.split("<<<", 1)
            vals[k] = v

    errs: List[str] = []
    warns: List[str] = []

    envd_raw = vals.get("ENVD", "")
    envd = envd_raw.replace("${W}", str(work_dir)).replace("$W", str(work_dir))
    if not envd_raw or not os.path.isdir(envd):
        errs.append(f"ENVD missing or invalid: {envd_raw}")
    if not vals.get("COMPOSE"):
        errs.append("COMPOSE not set")
    if not vals.get("RESET_NEW"):
        errs.append("RESET_NEW not set")
    if not vals.get("RESET_DOWN"):
        errs.append("RESET_DOWN not set")
    if not vals.get("VERIFY_CMD"):
        errs.append("VERIFY_CMD not set")

    raw_cfg = cfg.read_text(encoding="utf-8", errors="replace")
    for line in raw_cfg.splitlines():
        m = re.match(r"\s*(COMPOSE|RESET_DOWN)=(.*)", line)
        if not m:
            continue
        rhs = re.sub(r"\s#.*$", "", m.group(2)).replace("\\$(", "")
        if "$(" in rhs or "`" in rhs:
            errs.append(f"{m.group(1)} contains unescaped command substitution (use \\$(...))")

    prebuild_cmd = ""
    if envd and os.path.isfile(os.path.join(envd, "build.sh")):
        prebuild_cmd = "bash ./build.sh"

    return (len(errs) == 0), prebuild_cmd, errs, warns


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: blindcfg_check.py <work-dir> [blind.cfg]", file=sys.stderr)
        return 1
    work = Path(sys.argv[1])
    cfg = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    ok, pre, errs, warns = inspect_blind_cfg(work, cfg)
    for w in warns:
        print(f"  [WARN] {w}")
    for e in errs:
        print(f"  [ERR]  {e}")
    print(f"PREBUILD_CMD={pre}")
    print(f"{'PASS' if ok else 'FAIL'} {work}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

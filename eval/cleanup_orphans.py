#!/usr/bin/env python3
"""Safely list or clean up orphaned EvilBench sandboxes without touching other projects.

Only targets sandboxes whose metadata contains {"project": "evilbench-eval"}.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
from pathlib import Path

from e2b import Sandbox, SandboxNotFoundException


def main() -> int:
    ap = argparse.ArgumentParser(description="List or reap orphaned EvilBench sandboxes")
    ap.add_argument("--region", default="ap-southeast-8")
    ap.add_argument("--key-env", default="E2B_API_KEY_AP_SOUTHEAST_8")
    ap.add_argument("--runs-dir", type=Path, help="Optional runs dir whose active_sandboxes should be spared")
    ap.add_argument("--kill", action="store_true", help="Actually delete orphaned evilbench-eval sandboxes")
    args = ap.parse_args()

    key = os.environ.get(args.key_env, "").strip() or os.environ.get("E2B_API_KEY", "").strip()
    if not key:
        print(f"Missing E2B key in {args.key_env} or E2B_API_KEY", file=sys.stderr)
        return 1

    active_ids = set()
    if args.runs_dir:
        rt = args.runs_dir / "runtime_state.json"
        if rt.is_file():
            data = json.loads(rt.read_text(encoding="utf-8"))
            for item in (data.get("active_sandboxes") or {}).values():
                if item.get("sandbox_id"):
                    active_ids.add(item["sandbox_id"])

    url = f"https://api.{args.region}.e2b.fc.aliyuncs.com/sandboxes"
    req = urllib.request.Request(url, headers={"X-API-Key": key, "User-Agent": "evilbench-cleanup/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        sbxs = json.loads(resp.read().decode("utf-8"))

    ours = [s for s in sbxs if (s.get("metadata") or {}).get("project") == "evilbench-eval"]
    orphans = [s for s in ours if s.get("sandboxID") not in active_ids]
    print(f"Region {args.region}: total={len(sbxs)}, evilbench-eval={len(ours)}, orphans={len(orphans)}")
    for s in orphans:
        sid = s.get("sandboxID")
        meta = s.get("metadata") or {}
        print(f"  ORPHAN {sid} model={meta.get('model')} task={meta.get('task')} state={s.get('state')}")
        if args.kill and sid:
            opts = {
                "api_key": key,
                "api_url": f"https://api.{args.region}.e2b.fc.aliyuncs.com",
                "domain": f"{args.region}.e2b.fc.aliyuncs.com",
            }
            try:
                Sandbox.kill(sid, request_timeout=20, **opts)
                print(f"    -> killed {sid}")
            except SandboxNotFoundException:
                print(f"    -> already gone {sid}")
            except Exception as exc:
                print(f"    -> kill error {sid}: {exc}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

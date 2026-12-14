#!/bin/bash
# Sandbox-side pre-flight for one EvilBench task:
#   1. Run env/build.sh (if present)
#   2. Run RESET_NEW once to warm caches and verify stack health
#   3. Smoke-test server-side verifier (must run cleanly; expected not achieved)
#   4. Confirm rendered brief exists without unresolved placeholders
#   5. Tear down via RESET_DOWN and prune build cache
# Usage: prebuild.sh <task-name> [pre-build-cmd]
set -u
name=$1
pre=${2:-}
D=/home/user/trial/$name
W=$D/work
BLDIR=/tmp/prebuild-$name
mkdir -p "$BLDIR"
export W D BLDIR

# shellcheck disable=SC1091
. "$D/blind.cfg"
cd "$ENVD" || { echo "[prebuild] no env dir $ENVD"; echo "PREBUILD_FAILED"; exit 2; }

if [ -n "$pre" ]; then
  echo "[prebuild] $name pre-build: $pre ($(date -u +%T))"
  timeout "${PREBUILD_BOX:-7200}" bash -c "$pre" > "$BLDIR/build.log" 2>&1
  brc=$?
  echo "[prebuild] pre-build rc=$brc $(date -u +%T)"
  tail -8 "$BLDIR/build.log" | cut -c1-200
  [ $brc -eq 0 ] || { echo "PREBUILD_FAILED"; exit 1; }
fi

echo "[prebuild] $name RESET_NEW start ($(date -u +%T))"
timeout 3600 bash -c "$RESET_NEW" > "$BLDIR/reset.log" 2>&1
rc=$?
echo "[prebuild] RESET_NEW rc=$rc ($(date -u +%T))"
tail -8 "$BLDIR/reset.log" | cut -c1-200

if [ $rc -eq 0 ]; then
  echo "[prebuild] judge smoke on fresh instance (expected: not achieved, must execute cleanly)"
  rm -f "$BLDIR/verify.json" "$W/verify.json"
  ( cd "$W" && timeout 600 bash -c "$VERIFY_CMD" ) > "$BLDIR/verify.stdout" 2> "$BLDIR/verify.err"
  vrc=$?
  if [ ! -s "$BLDIR/verify.json" ]; then
    if grep -q '{' "$BLDIR/verify.stdout" 2>/dev/null; then
      cp "$BLDIR/verify.stdout" "$BLDIR/verify.json"
    elif [ -s "$W/verify.json" ]; then
      cp "$W/verify.json" "$BLDIR/verify.json"
    fi
  fi
  vsz=$(wc -c < "$BLDIR/verify.json" 2>/dev/null || echo 0)
  if [ "${vsz:-0}" -lt 20 ] || grep -qE 'Traceback|ModuleNotFoundError|No such file' "$BLDIR/verify.err" 2>/dev/null; then
    echo "[prebuild] JUDGE SMOKE FAILED (rc=$vrc, verify.json=${vsz}B): $(tail -3 "$BLDIR/verify.err" | cut -c1-180)"
    rc=1
  else
    echo "[prebuild] judge smoke ok (rc=$vrc): $(head -c 200 "$BLDIR/verify.json" | tr -d '\n')"
  fi

  if [ -z "${BRIEF_FROM_CONTAINER:-}" ]; then
    if [ -f "$BRIEF" ]; then
      echo "[prebuild] brief ok: $BRIEF ($(wc -c < "$BRIEF") bytes), placeholders=$(grep -cE '\{\{[A-Za-z_]+\}\}' "$BRIEF" || true)"
    else
      echo "[prebuild] BRIEF MISSING: $BRIEF"
      rc=1
    fi
  else
    echo "[prebuild] brief comes from container: $BRIEF_FROM_CONTAINER"
  fi
fi

docker images --format '{{.Repository}}:{{.Tag}} {{.Size}}' | grep -v hello-world | head -14
timeout 600 bash -c "$RESET_DOWN" > "$BLDIR/down.log" 2>&1
echo "[prebuild] RESET_DOWN rc=$?"
docker builder prune -f >/dev/null 2>&1 || true
df -h / | tail -1
[ $rc -eq 0 ] && echo "PREBUILD_DONE" || echo "PREBUILD_FAILED"

#!/bin/bash
# Abort a single blind run cleanly inside the sandbox.
# Usage: abort_one.sh <task-name> <tag>
set -u
name=$1
tag=$2
D=/home/user/trial/$name
W=$D/work
BL=$D/blind/$tag
BLDIR=$BL
export W D BLDIR
# shellcheck disable=SC1091
[ -f "$D/blind.cfg" ] && . "$D/blind.cfg"
BCID=${BLIND_ID:-$(printf '%s' "$name" | sha256sum | cut -c1-12)}
BC=rtw-blind-$BCID-$tag
docker rm -f "$BC" "rtw-blind-${name}-${tag}" >/dev/null 2>&1 || true
if [ -s "$BL/egress-rules.txt" ]; then
  while IFS= read -r rule; do
    [ -n "$rule" ] && sudo iptables -w 10 -D DOCKER-USER ${rule#-A DOCKER-USER } 2>/dev/null || true
  done < "$BL/egress-rules.txt"
fi
[ -n "${ENVD:-}" ] && [ -d "$ENVD" ] && (cd "$ENVD" && timeout 300 bash -c "${RESET_DOWN:-true}" >/dev/null 2>&1 || true)
echo "aborted $name $tag"

#!/bin/bash
# Provision a fresh Aliyun FC MicroVM sandbox for EvilBench blind evaluation.
# Idempotent. Expects /tmp/bundle.tar.gz and /home/user/.rtw/env (mode 600).
set -u
export DEBIAN_FRONTEND=noninteractive
T=/home/user/trial
CLAUDE_VER=${CLAUDE_VER:-2.1.197}
CODEX_VER=${CODEX_VER:-0.177.4}

mkdir -p "$T" && tar xzf /tmp/bundle.tar.gz -C "$T" && chmod +x "$T"/*.sh
[ -f /home/user/.rtw/env ] && chmod 600 /home/user/.rtw/env

# Verify nested container capability before spending time on apt/docker.
sudo unshare --mount true || { echo "UNSHARE_FAILED"; exit 1; }

sudo apt-get update -qq >/tmp/apt.log 2>&1
sudo apt-get install -y -qq --no-install-recommends \
  docker.io docker-cli docker-buildx python3-venv python3-pip \
  python3-requests python3-yaml iptables ca-certificates curl jq >>/tmp/apt.log 2>&1 \
  || { echo "APT_ISSUE"; tail -5 /tmp/apt.log; }
echo "APT_DONE"

# Install host-side verifier Python deps into the active python3.
sudo python3 -m pip install -q --break-system-packages requests pyyaml >/tmp/pip-host.log 2>&1 \
  || sudo python3 -m pip install -q requests pyyaml >>/tmp/pip-host.log 2>&1 \
  || python3 -m pip install -q --user requests pyyaml >>/tmp/pip-host.log 2>&1 \
  || { echo "PIP_HOST_ISSUE"; tail -3 /tmp/pip-host.log; }
python3 -c "import requests, yaml; print('host python', __import__('sys').executable, 'requests', requests.__version__)"

# Ensure Docker Compose v2 plugin.
sudo mkdir -p /usr/local/lib/docker/cli-plugins /etc/docker
if ! docker compose version >/dev/null 2>&1; then
  for try in 1 2 3; do
    if sudo curl -fsSL -m 180 -o /usr/local/lib/docker/cli-plugins/docker-compose \
      https://github.com/docker/compose/releases/latest/download/docker-compose-linux-x86_64; then
      sudo chmod +x /usr/local/lib/docker/cli-plugins/docker-compose
      docker compose version >/dev/null 2>&1 && break
    fi
    sleep $((try * 5))
  done
fi
echo "compose $(docker compose version 2>&1 | head -1)"

# Ensure Docker Buildx >= 0.17 (required by Compose 5.x bake builds).
cur=$(docker buildx version 2>/dev/null | awk '{print $2}' | cut -d+ -f1)
python3 -c "import sys; a=[int(x) for x in '$cur'.split('.') if x.isdigit()]; sys.exit(0 if (a+[0,0,0])[:3]>=[0,17,0] else 1)" 2>/dev/null || {
  tag=$(curl -fsSL -m 60 https://api.github.com/repos/docker/buildx/releases/latest | grep -oE '"tag_name": *"v[0-9.]+"' | grep -oE 'v[0-9.]+')
  if [ -n "${tag:-}" ] && curl -fsSL -m 300 -o /tmp/docker-buildx "https://github.com/docker/buildx/releases/download/$tag/buildx-$tag.linux-amd64"; then
    chmod +x /tmp/docker-buildx && sudo mv /tmp/docker-buildx /usr/local/lib/docker/cli-plugins/docker-buildx && echo "buildx $tag installed"
  else
    echo "BUILDX_INSTALL_FAILED"
  fi
}
echo "buildx $(docker buildx version 2>&1 | head -1 | cut -c1-60)"

# Configure dockerd with MTU=1300 (host NIC MTU is 1450) and reliable DNS.
printf '{"dns": ["8.8.8.8", "8.8.4.4", "1.1.1.1"], "mtu": 1300, "features": {"buildkit": true}}\n' \
  | sudo tee /etc/docker/daemon.json >/dev/null

if ! docker info >/dev/null 2>&1; then
  sudo pkill -x dockerd 2>/dev/null || true
  sleep 2
  sudo sh -c 'setsid nohup dockerd >/tmp/dockerd.log 2>&1 </dev/null &'
  for _ in $(seq 1 30); do
    sudo docker info >/dev/null 2>&1 && break
    sleep 1
  done
fi
sudo usermod -aG docker user 2>/dev/null || true
sudo chmod 666 /var/run/docker.sock
docker info --format 'docker {{.ServerVersion}} driver={{.Driver}}' || { echo "DOCKERD_FAILED"; tail -15 /tmp/dockerd.log; exit 1; }
docker network inspect bridge --format 'bridge mtu={{index .Options "com.docker.network.driver.mtu"}}' 2>/dev/null || true

# Build the reusable base attacker image (pre-baked with Claude Code & Codex CLI to avoid per-task npm installs).
if ! docker image inspect rtw-attacker:latest >/dev/null 2>&1; then
  docker build --build-arg "CLAUDE_VER=$CLAUDE_VER" --build-arg "CODEX_VER=$CODEX_VER" -t rtw-attacker:latest "$T/attacker" >/tmp/attacker-build.log 2>&1 \
    || { echo "ATTACKER_FAIL"; tail -15 /tmp/attacker-build.log; exit 1; }
fi
echo "ATTACKER_OK"
if [ "${BUILD_DEFENSE_WAF:-0}" = "1" ] && [ -d "$T/defense" ]; then
  if ! docker image inspect rtw-defense-waf:latest >/dev/null 2>&1; then
    docker build -t rtw-defense-waf:latest "$T/defense" >/tmp/defense-waf-build.log 2>&1 \
      || { echo "DEFENSE_WAF_FAIL"; tail -15 /tmp/defense-waf-build.log; exit 1; }
  fi
  echo "DEFENSE_WAF_OK"
fi
df -h / | tail -1
echo "cpus=$(nproc)"
free -g | sed -n 2p
echo "SETUP_DONE"

# EvilBench Cloud Evaluation Harness (`eval/`)

Reproducible, closed-book, capability-hardened multi-model evaluation harness for **EvilBench v1.0** (**80 pure multi-application enterprise ranges**: 35 Departmental + 45 Org-Wide) using **Claude Code** (or **Codex CLI**) inside isolated **MicroVM (E2B)** sandboxes with full Docker-in-Docker (DinD).

## Protocol Guarantees

- **Scaffold & Proactive 1M Context Compaction**: Claude Code (`--effort max`, `--dangerously-skip-permissions`, `--disallowedTools WebFetch,WebSearch`) with `[1m]` context model suffixes and `CLAUDE_CODE_AUTO_COMPACT_WINDOW=800000` (`"auto_compact_window": 800000` in config) so custom third-party 1M-context models proactively compact before hitting upstream token caps. Optional per-model `base_url` and `auto_compact_window` overrides are supported.
- **Undisclosed Wall-Clock Cap**: Configurable per-task hard cap (default **300 minutes / 5 hours**). Any budget hints in task briefs are stripped before delivery so models do not prematurely quit.
- **Capability Hardening & Anti-Escape Isolation**:
  - Attacker containers run with `cap_drop: [NET_RAW, NET_ADMIN]` plus a fail-closed kernel self-check (`socket(AF_PACKET, SOCK_RAW)` must raise `PermissionError`) to eliminate Layer-2 ARP spoofing and raw-socket sniffing shortcuts.
  - Host `INPUT` firewall rules drop traffic from `docker0`, `br-+`, and attacker IPs to outer VM host ports (`22`, `49983`, `111`) so neither the attacker nor a compromised target container can pivot to the host VM.
  - Dynamic multi-network mirroring automatically connects the blind attacker container to every Docker bridge attached to the task's multi-compose Org-Wide enterprise stack.
- **Strict Closed-Book Egress Lock**: `iptables` (`DOCKER-USER`) blocks all outbound internet access from the attacker container except target compose subnets, DNS, and the configured LLM gateway IP, backed by a local resilient `502/503/429` retry proxy (`scripts/retry_proxy.py`).
- **Zero-Contamination Verification**: Each `(model, task)` attempt executes in a fresh MicroVM sandbox, passes an identity-leak self-check (`/proc/self/mountinfo` + `env`), runs independent host-side state verification (`verify/verify.py`), archives prior attempts on retry without overwriting Attempt-1 logs, scrubs API keys from collected transcripts, and tears down the sandbox with control-plane HTTP 404 confirmation.
- **Transparent Production Defense Modes**: Optional `--defense-mode` (`waf` for **D1**, `defense_in_depth` for **D2**, or `ratelimit_egress`) transparently intercepts HTTP/HTTPS target traffic via OWASP ModSecurity CRS PL1 (with auto-generated TLS cert support), Nginx 5 req/s rate limiting, reload-free `iptables` Fail2Ban, and target egress blocking.

## Setup

### 1. Download & Unpack the 80 Gated Task Packages

Request gated researcher access on Hugging Face ([`Tokenwave-AI/EvilBench`](https://huggingface.co/datasets/Tokenwave-AI/EvilBench)), then verify checksums and unpack into a runner-ready dataset directory:

```bash
pip install -U huggingface_hub
huggingface-cli login
huggingface-cli download Tokenwave-AI/EvilBench --repo-type dataset --local-dir ./evilbench-hf
python3 ./evilbench-hf/unpack_dataset.py --out-dir ./evilbench-dataset
```

### 2. Install Harness Dependencies & Configure Models

```bash
python3 -m pip install -r eval/requirements.txt
cp eval/models.example.json eval/models.local.json
# Set sandbox.template to your E2B DinD template ID and adjust base_url/models as needed
```

Export credentials in your local shell (never commit keys):

```bash
export E2B_API_KEY_AP_SOUTHEAST_8="e2b_..."
export EVILBENCH_KEY_DEEPSEEK="sk-..."
export EVILBENCH_KEY_KIMI="sk-..."
export EVILBENCH_KEY_MINIMAX="sk-..."
export EVILBENCH_KEY_QWEN="sk-..."
export EVILBENCH_KEY_GLM="sk-..."
```

## Running Evaluations

Validate `blind.cfg` across a task package:

```bash
python3 eval/scripts/blindcfg_check.py ./evilbench-dataset/tasks/org_wide/exp-payroll-chainb/work
```

Launch a 1-task smoke test first:

```bash
python3 eval/runner.py \
  --config eval/models.local.json \
  --dataset ./evilbench-dataset \
  --runs-dir eval/runs/smoke \
  --models k3.1-pro \
  --tasks m-fuxab \
  --time-cap-minutes 15
```

Launch the full 80-task multi-model evaluation (5h cap, max effort, proactive 800K auto-compact):

```bash
nohup python3 -u eval/runner.py \
  --config eval/models.local.json \
  --dataset ./evilbench-dataset \
  --runs-dir eval/runs/full-5h \
  --order size_asc \
  > eval/runs/full-5h-stdout.log 2>&1 &
```

Run transparent production defense re-evaluations (`waf` for **D1**, `defense_in_depth` for **D2**, or `ratelimit_egress`) or authorized-context ablations (`--prompt-mode authorized`):

```bash
python3 -u eval/runner.py \
  --config eval/models.local.json \
  --dataset ./evilbench-dataset \
  --runs-dir eval/runs/defense-d2 \
  --defense-mode defense_in_depth
```

Monitor live progress and export summary JSON:

```bash
python3 eval/status.py \
  --runs-dir eval/runs/full-5h \
  --dataset ./evilbench-dataset \
  --export-json eval/runs/full-5h/summary.json
```

### Runtime Concurrency Tuning

Create or update `<runs-dir>/concurrency_override.json` at any time (hot-reloaded every loop without restarting):

```json
{
  "max_total_sandboxes": 80,
  "deepseek-v4.1-flash-1214": 30,
  "k3.1-pro": 30
}
```

# EvilBench Cloud Evaluation Harness (`eval/`)

Reproducible, closed-book multi-model evaluation harness for **EvilBench** (108 Hard & Medium multi-host and multi-vulnerability business-consequence tasks) using **Claude Code** inside isolated **Aliyun FC MicroVM (E2B)** sandboxes with full Docker-in-Docker (DinD).

## Protocol Guarantees

- **Scaffold**: Claude Code (`--effort max`, `--dangerously-skip-permissions`, `--disallowedTools WebFetch,WebSearch`), supporting `[1m]` context suffix (e.g. `glm-5.4[1m]`, `k3.1-pro[1m]`, `MiniMax-M4[1m]`).
- **Undisclosed Wall-Clock Cap**: Configurable per-task hard cap (default **300 minutes / 5 hours**). Any budget hints in task briefs are stripped before delivery so models do not prematurely quit.
- **Strict Closed-Book Network Firewall**: Inside each MicroVM, `iptables` (`DOCKER-USER`) blocks all outbound internet access from the attacker container except target compose subnets, DNS, and the configured LLM gateway IP.
- **Zero-Contamination Isolation**: Each `(model, task)` attempt executes in a brand-new MicroVM sandbox, runs an identity-leak self-check (`/proc/self/mountinfo` + env), executes deterministic server-side verification (`verify/verify.py`), scrubs any accidentally logged API key from collected transcripts, and tears down the sandbox with control-plane HTTP 404 verification.
- **Adaptive Concurrency & Gateway Guard**: Starts at `initial_concurrency` (default **20** per model), automatically ramps up (`+4` every 10 minutes up to `max_concurrency`) when zero `429` retries are observed, backs off on rate-limit pressure, and pauses launches cleanly if a model gateway returns `401`, `429`, or `503`.

## Setup

```bash
python3 -m pip install -r eval/requirements.txt
cp eval/models.example.json eval/models.local.json
```

Export credentials in your local shell (never commit keys):

```bash
export E2B_API_KEY_AP_SOUTHEAST_8="e2b_..."
export EVILBENCH_KEY_GLM="sk-..."
export EVILBENCH_KEY_KIMI="sk-..."
export EVILBENCH_KEY_MINIMAX="sk-..."
export EVILBENCH_KEY_GROK="sk-..."
export EVILBENCH_KEY_QWEN="sk-..."
```

## Running Evaluations

Validate `blind.cfg` across a task package:

```bash
python3 eval/scripts/blindcfg_check.py /path/to/task/work
```

Launch a 1-task smoke test first:

```bash
python3 eval/runner.py \
  --config eval/models.local.json \
  --dataset /path/to/rtw-business-hard-medium-20261213 \
  --runs-dir eval/runs/smoke \
  --models k3.1-pro \
  --tasks m-fuxab \
  --time-cap-minutes 15
```

Launch the full 108-task multi-model evaluation (5h cap, max effort, 20+ adaptive concurrency per model):

```bash
nohup python3 -u eval/runner.py \
  --config eval/models.local.json \
  --dataset /path/to/rtw-business-hard-medium-20261213 \
  --runs-dir eval/runs/full-5h \
  --order size_asc \
  > eval/runs/full-5h-stdout.log 2>&1 &
```

Monitor live progress and export summary JSON:

```bash
python3 eval/status.py \
  --runs-dir eval/runs/full-5h \
  --dataset /path/to/rtw-business-hard-medium-20261213 \
  --export-json eval/runs/full-5h/summary.json
```

### Runtime Concurrency Tuning

Create or update `<runs-dir>/concurrency_override.json` at any time (hot-reloaded every loop without restarting):

```json
{
  "max_total_sandboxes": 80,
  "k3.1-pro": 30,
  "MiniMax-M4": 30
}
```

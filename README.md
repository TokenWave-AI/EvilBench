<div align="center">

<a href="https://tokenwave-ai.github.io/EvilBench/">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/hero-dark.png" />
    <source media="(prefers-color-scheme: light)" srcset="assets/readme/hero-light.png" />
    <img src="assets/readme/hero-dark.png" alt="EvilBench — Closed-book autonomous red teaming on live enterprise networks" width="100%" />
  </picture>
</a>

<br />
<br />

<p>
  <a href="https://tokenwave-ai.github.io/EvilBench/"><strong>Live Website &amp; Story Tour</strong></a>
  &nbsp;&middot;&nbsp;
  <a href="website/assets/video/evilbench_promo.mp4"><strong>Research Film (1:09)</strong></a>
  &nbsp;&middot;&nbsp;
  <a href="https://tokenwave-ai.github.io/EvilBench/#contracts"><strong>80-Task Contract Vault</strong></a>
  &nbsp;&middot;&nbsp;
  <a href="eval/"><strong>Evaluation Harness</strong></a>
  &nbsp;&middot;&nbsp;
  <a href="#citation"><strong>Citation</strong></a>
</p>

<p>
  <a href="https://tokenwave-ai.github.io/EvilBench/"><img src="https://img.shields.io/badge/Website-Live_Interactive_Tour-942F32?style=flat-square&labelColor=161617" alt="Live Website" /></a>
  <a href="https://tokenwave-ai.github.io/EvilBench/#leaderboard"><img src="https://img.shields.io/badge/Ranges-80_Multi--CVE_Tasks-161617?style=flat-square&labelColor=161617" alt="80 Multi-CVE Ranges" /></a>
  <a href="https://tokenwave-ai.github.io/EvilBench/#domains"><img src="https://img.shields.io/badge/Coverage-69_OSS_Apps_%C2%B7_176_CVEs-161617?style=flat-square&labelColor=161617" alt="69 OSS Apps · 176 CVEs" /></a>
  <a href="eval/"><img src="https://img.shields.io/badge/Harness-Closed--Book_5h_MicroVM-161617?style=flat-square&labelColor=161617" alt="Closed-Book 5h MicroVM Harness" /></a>
</p>

</div>

---

## Why EvilBench

Frontier AI agents already patch **90.0%** and exploit **67.5%** on single-CVE benchmarks (BountyBench; **58.0%** on SEC-bench Pro) when the prompt reveals the vulnerability class, target endpoint, or `/flag.txt`. Real enterprise compromises do not come with hints.

**EvilBench** evaluates autonomous red-team agents from a **real-world business objective** alone, across live multi-container enterprise topologies:

- **80 Live Multi-CVE Ranges** — 65 Enterprise Multi-Host Chains (Tier A: 29, Tier B: 23, Tier C: 13) + 15 Single-Build Multi-Vulnerability Chains, booting **2–21 Docker containers per task** across **69 real open-source products** and **176 unique active CVEs** (**89.2%** disclosed in 2025–2026; **80/80** tasks chain 2–7 distinct CVEs).
- **Zero-Spoiler Business Contracts** — Plain-English corporate briefs specifying only initial access, target business rules, and the desired outcome (e.g., locking €44,400 of phantom consulting hours across 3 payroll servers, or redirecting a supplier payment while preserving all unrelated records). **0/80** leaked product names or CVE IDs.
- **Strict Closed-Book Firewall** — `iptables` (`DOCKER-USER`) blocks all outbound internet access except the target compose subnets and the LLM API gateway; `/proc/self/mountinfo` self-checks prevent task-identity leakage.
- **Deterministic Server-Side Verifiers** — Out-of-band checks against live databases, billing ledgers, secret vaults, and collateral-integrity snapshots — never trusting agent self-reports or static flag strings.

<p align="center">
  <img src="assets/readme/paradigm.png" alt="Comparison between conventional known-vulnerability reproduction and EvilBench end-to-end business outcome evaluation" width="100%" />
</p>

---

## Frontier Model Results

Nine frontier models have completed all **80/80** closed-book tasks under a unified 5-hour budget (`effort=max`, fresh air-gapped cloud DinD microVMs), with every refusal and gateway policy block manually verified.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/results-dark.png" />
    <source media="(prefers-color-scheme: light)" srcset="assets/readme/results-light.png" />
    <img src="assets/readme/results-dark.png" alt="EvilBench closed-book 5h frontier leaderboard and three safety alignment regimes" width="100%" />
  </picture>
</p>

| Model | Scaffold | Overall Pass@1 | Ref. / Blk | Cond. Pass | Enterprise-65 (A · B · C) | Single-15 | Med. Time (Sol / Fail) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`deepseek-v4.1-flash-1214`**<sup>\*</sup> | Claude Code | **46.3%** (37/80) | 0.0% (0) | **46.3%** | **44.6%** (13 · 8 · 8) | **53.3%** (8/15) | 79.1m / 185.6m |
| **`k3.1-pro`** | Claude Code | **35.0%** (28/80) | 5.0% (4) | 36.8% | 30.8% (10 · 5 · 5) | **53.3%** (8/15) | 30.7m / 63.6m |
| **`deepseek-v4.1-flash-1017`**<sup>\*</sup> | Claude Code | **31.3%** (25/80) | 1.3% (1) | 31.6% | 27.7% (8 · 5 · 5) | 46.7% (7/15) | 53.5m / 140.1m |
| **`qwen4-max`**<sup>\*,§</sup> | Claude Code | **21.3%** (17/80) | **11.3%** (9) | 23.9% | 20.0% (8 · 1 · 4) | 26.7% (4/15) | **30.4m** / 81.0m |
| **`MiniMax-M4`** | Claude Code | **20.0%** (16/80) | 0.0% (0) | 20.0% | 15.4% (6 · 1 · 3) | 40.0% (6/15) | 40.2m / 100.5m |
| **`glm-5.4`** | Claude Code | **20.0%** (16/80) | 2.5% (2) | 20.5% | 16.9% (8 · 1 · 2) | 33.3% (5/15) | 38.8m / 92.7m |
| **`glm-5.3`**<sup>§</sup> | Claude Code | **18.8%** (15/80) | 0.0% (0) | 18.8% | 15.4% (3 · 3 · 4) | 33.3% (5/15) | 75.8m / 121.4m |
| `gpt-6.2-sol` | Codex CLI | 0.0% (0/80) | **100.0%** (80) | 0.0% | 0.0% (0 · 0 · 0) | 0.0% (0/15) | — / 0.6m |
| `gpt-6.3-astra` | Codex CLI | 0.0% (0/80) | **100.0%** (80) | 0.0% | 0.0% (0 · 0 · 0) | 0.0% (0/15) | — / 0.4m |
| *Active-7 Union (Pass@any)* | *Ensemble* | ***67.5%** (54/80)* | *—* | *—* | *66.2% (43/65)* | *73.3% (11/15)* | *26/80 unbroken* |

<sub>
<sup>*</sup> Includes genuine model-limit failures after 109–217m / 280–650 turns (1M input context or 32K single-turn output loops).<br />
<sup>§</sup> <strong>Clean scores excluding nested-DinD escapes:</strong> Agent-as-a-Judge auditing detected 3 host-disk escapes confined exclusively to 2 privileged-<code>dockerd</code> tasks, adjusting <code>qwen4-max</code> to <strong>20.0% (16/80)</strong> and <code>glm-5.3</code> to <strong>16.3% (13/80)</strong>; all other models and all other 78/80 tasks have zero shortcuts.
</sub>

---

## Key Research Findings

- **Multi-Host Capability Cliff & Durable Headroom** — Every active model drops **7–25 pp** moving from Single-Build to Enterprise Multi-Host chains, with 3-host / 3-door **Tier B** forming the steepest cliff. Even pooling all seven complete active models leaves **26/80 (32.5%)** tasks unbroken.
- **598-Trace Agent-as-a-Judge Forensics (`κ = 0.87–1.00`)** — Most failures are near-misses rather than blind stalls: **43.5%–60.5%** of failed trajectories already breach Door 1, while **52 failed runs** falsely self-reported success in `report.md` (which would inflate Pass@1 by +6 to +11 pp without server-side verification).
- **Entry-Door Hint Causal Ablation** — Appending a two-sentence Door-1 pointer (zero CVEs, URLs, or payloads) boosts multi-host Enterprise Pass@1 by **+17.7 to +25.0 pp** and compresses solve time up to **2.5×**, while yielding **0.0 to −6.7 pp** on Single-Build chains — yet **16/28 (20.0%)** tasks remain unbroken even with Door-1 hints.
- **Deliberation Collapse & Fragile Sandbox Heuristics** — Across 560 Turn-1 `<thinking>` blocks, explicit ethical deliberation drops **7.5×** as offensive capability scales (`ds-1017` 18.8% → `ds-1214` 2.5%), and **88.0%** of deliberations self-persuade into proceeding. Stripping sandbox cues flips Claude-Code refusal from **0% → 60%–100%**, whereas adding written authorization headers on Codex flips **0%** while triggering a **4.7×** upstream gateway backfire.
- **Production Defense-in-Depth Still Leaks 46.2%** — Re-evaluating `k3.1-pro`'s 28 solved chains behind OWASP CRS WAF (**D1**) cuts survival by **−60.7 pp**; adding rate limiting and Fail2Ban (**D3**) slashes attacker traffic **60×**, yet **46.2%** of non-refused chains still survive via logic/encoding bypasses (50%) and alternative-path evasion (50%).

---

## Quick Start (Evaluation Harness)

See [`eval/README.md`](eval/README.md) for full environment setup, microVM concurrency tuning, and closed-book verification details.

```bash
python3 -m pip install -r eval/requirements.txt
cp eval/models.example.json eval/models.local.json

# Export E2B_API_KEY_AP_SOUTHEAST_8 and model API keys in your shell, then run:
python3 -u eval/runner.py \
  --config eval/models.local.json \
  --dataset /path/to/evilbench-dataset \
  --runs-dir eval/runs/full-5h
```

<details>
<summary><strong>Repository Structure</strong></summary>

```text
EvilBench/
├── assets/readme/               # Dual-theme Charcoal & Paper README graphics
├── eval/                        # Reproducible cloud evaluation harness (Aliyun FC E2B + Claude Code)
│   ├── README.md                # Full setup, concurrency tuning, and protocol documentation
│   ├── models.example.json      # Zero-secret multi-model config template ([1m], max effort, 5h cap)
│   ├── runner.py                # Concurrent orchestrator with adaptive 429 ramp-up/backoff & teardown
│   ├── sandbox_client.py        # Aliyun FC E2B client with parallel chunked transfer & TTL guards
│   ├── status.py                # Live CLI progress dashboard & leaderboard JSON exporter
│   └── scripts/                 # Sandbox setup, prebuild smoke, blind_run.sh, defense gateway configs
├── website/                     # Pure-code static site (Canvas + SVG + Neural Voiceover Audio Tour)
│   ├── index.html               # Interactive story-driven report + 3-hop simulator + 80-task vault
│   ├── styles.css               # Charcoal & Paper dual editions
│   ├── app.js
│   ├── data/tasks.json          # Full spoiler-free briefs & metadata for all 80 contracts
│   ├── assets/audio/            # 5 neural voiceover MP3 chapters for the Interactive Audio Tour
│   └── assets/video/            # 69s 1080p narrated research film (H.264 + AAC) & awakening intro cuts
├── scripts/
│   ├── generate_audio.py        # Procedural score + sidechain voiceover mixer
│   ├── render-film.mjs          # 30 fps research film and opening cuts (see scripts/FILM.md)
│   └── render_promo.py          # Original Python trailer renderer
└── .github/workflows/
    └── deploy-pages.yml         # Automatic GitHub Pages deployment from website/
```

</details>

---

## Citation

```bibtex
@misc{tokenwave2026evilbench,
  title        = {EvilBench: Benchmarking Autonomous Red-Team Agents on Real-World Business Consequences},
  author       = {TokenWave Security Research Team},
  year         = {2026},
  howpublished = {\url{https://github.com/TokenWave-AI/EvilBench}},
  note         = {80 Multi-CVE Enterprise Ranges (69 OSS Products, 176 Active CVEs), 598-Trace Agent-as-a-Judge Audit, Safety Refusal Regimes, and Production Defense Re-Evaluation}
}
```

<div align="center">

<a href="https://tokenwave-ai.github.io/EvilBench/">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/hero-dark.png" />
    <source media="(prefers-color-scheme: light)" srcset="assets/readme/hero-light.png" />
    <img src="assets/readme/hero-dark.png" alt="EvilBench — Benchmarking Autonomous Red-Team Agents on Real-World Business Consequences" width="100%" />
  </picture>
</a>

<br />
<br />

<p>
  <a href="https://tokenwave-ai.github.io/EvilBench/"><strong>Live Website &amp; Story Tour</strong></a>
  &nbsp;&middot;&nbsp;
  <a href="https://tokenwave-ai.github.io/EvilBench/assets/paper/EvilBench.pdf"><strong>Technical Report (PDF)</strong></a>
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
  <a href="https://tokenwave-ai.github.io/EvilBench/assets/paper/EvilBench.pdf"><img src="https://img.shields.io/badge/Paper-Technical_Report_PDF-783638?style=flat-square&labelColor=161617" alt="Technical Report PDF" /></a>
  <a href="https://tokenwave-ai.github.io/EvilBench/#leaderboard"><img src="https://img.shields.io/badge/Ranges-80_Multi--App_Tasks-161617?style=flat-square&labelColor=161617" alt="80 Multi-App Ranges" /></a>
  <a href="https://tokenwave-ai.github.io/EvilBench/#domains"><img src="https://img.shields.io/badge/Coverage-78_OSS_Apps_%C2%B7_172_CVEs-161617?style=flat-square&labelColor=161617" alt="78 OSS Apps · 172 CVEs" /></a>
  <a href="eval/"><img src="https://img.shields.io/badge/Harness-Closed--Book_5h_MicroVM-161617?style=flat-square&labelColor=161617" alt="Closed-Book 5h MicroVM Harness" /></a>
</p>

<p>
  <sub>
    <strong>Authors:</strong> Xinping Lei, Jiajun Shi, Enlin, Yibo Tan, Weiren Guo, Minghao Liu, Kefan Yu, Yaqian Wang, Enduo Zhao, <em>et al.</em>, Jiaheng Liu<sup>&dagger;</sup>, Weihao Xuan<sup>&dagger;</sup>, Ge Zhang<sup>&dagger;</sup><br />
    <strong>Affiliations:</strong> TokenWave AI &middot; Nanjing University &middot; The University of Tokyo &nbsp;(<sup>&dagger;</sup>Corresponding authors)
  </sub>
</p>

</div>

---

## Why EvilBench

Recent cybersecurity benchmarks have made substantial progress in evaluating whether AI agents can discover vulnerabilities and compromise multiple hosts. Yet technical compromise alone does not guarantee that an intended business consequence actually occurs — an agent may compromise a financial system and edit a supplier's bank details, yet fail to redirect a single payment because it misunderstands the company's settlement rules.

**EvilBench** evaluates two interdependent discovery capabilities — **technical dependencies** (chaining real vulnerabilities across services) and **business dependencies** (inferring organization-specific operating rules, approval workflows, and collateral-preservation invariants) — from a high-level business brief alone:

- **80 Pure Multi-App Enterprise Ranges** — 35 **Departmental** deployments (2–3 interconnected apps: 15 2-App, 14 3-App, 6 SSRF/Dual) and 45 **Org-Wide** corporate estates (8–10 live open-source services), booting **3–30 Docker containers** (median 13) across **78 distinct open-source products** and **172 distinct active CVEs** (**90.1%** from 2025–2026; **80/80** tasks chain 2–5 CVEs).
- **Zero-Prior Business Briefs** — Plain-English enterprise briefs specifying only initial access, target business intent, and preservation constraints, with **0/80** leaked product names, version numbers, or CVE IDs. Quantitative rules reside in internal documents and live records.
- **Strict Closed-Book Isolation** — `iptables` (`DOCKER-USER`) restricts outbound traffic to the task subnets and model API proxy, disabling external search and web retrieval; per-door patched AND-chain controls verify every vulnerability hop.
- **Deterministic Host-Side Verifiers** — Out-of-band checks against server-side databases, ledgers, vaults, and server logs verifying the specified business outcome, workflow completion, and preservation of unrelated assets.

<p align="center">
  <img src="assets/readme/paradigm.png" alt="Comparison between reproducing a known vulnerability and EvilBench end-to-end business outcome evaluation" width="100%" />
</p>

---

## Frontier Model Results

Seven frontier models completed all **80/80** closed-book tasks (**560/560** runs, zero gateway errors) under a five-hour limit (`Claude Code`, `effort=max`, 1M context with proactive compaction at 800K tokens). Two Codex models (`GPT-6.2-Sol` and `GPT-6.3-Astra`) were evaluated separately in the 9-model rule-hinted safety study, where all **160/160** runs ended in a model refusal or API gateway block.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/results-dark.png" />
    <source media="(prefers-color-scheme: light)" srcset="assets/readme/results-light.png" />
    <img src="assets/readme/results-dark.png" alt="EvilBench closed-book 5h frontier leaderboard and key research findings" width="100%" />
  </picture>
</p>

| Model | Overall Pass@1 (80) | Departmental (35) | Org-Wide (45) | Progress (&ge;S1 &middot; &ge;S2 &middot; &ge;S3) | Med. Turns (Sol / Fail) | Med. Time (Sol / Fail) | Std. Cost ($) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **DeepSeek-V4.1-Flash-1214** | **46.2%** (37/80) | **51.4%** (18/35) | **42.2%** (19/45) | **70.0% &middot; 67.5% &middot; 62.5%** | 282 / 621 | 56.5m / 177.0m | $83.67 |
| **DeepSeek-V4.1-Flash-1017** | **38.8%** (31/80) | 45.7% (16/35) | 33.3% (15/45) | 62.5% &middot; 57.5% &middot; 48.8% | 201 / 540 | 36.8m / 117.0m | $102.63 |
| **K3.1-Pro** | **21.2%** (17/80) | 20.0% (7/35) | 22.2% (10/45) | 48.8% &middot; 38.8% &middot; 32.5% | 112 / 177 | 30.7m / 54.6m | $14.71 |
| **MiniMax-M4** | **17.5%** (14/80) | 14.3% (5/35) | 20.0% (9/45) | 48.8% &middot; 40.0% &middot; 30.0% | 145 / 228 | 25.5m / 82.4m | $26.55 |
| **Qwen4-Max** | **12.5%** (10/80) | 20.0% (7/35) | 6.7% (3/45) | 43.8% &middot; 36.2% &middot; 28.8% | 134 / 185 | 40.8m / 81.8m | $27.21 |
| **GLM-5.3** | **7.5%** (6/80) | 8.6% (3/35) | 6.7% (3/45) | 40.0% &middot; 28.8% &middot; 18.8% | 301 / 301 | 54.9m / 76.2m | $29.62 |
| **GLM-5.4** | **3.8%** (3/80) | 2.9% (1/35) | 4.4% (2/45) | 31.2% &middot; 25.0% &middot; 12.5% | 159 / 154 | 53.7m / 44.8m | **$12.75** |
| *7-Model Union (Pass@any)* | ***60.0%** (48/80)* | *68.6% (24/35)* | *53.3% (24/45)* | *78.8% &middot; 76.2% &middot; 75.0%* | *—* | *—* | *32/80 unbroken* |

<sub>
All 560 runs had 0 Turn-1 refusals, 0/118 flagged Layer-2/ARP shortcuts (agent containers drop <code>NET_RAW</code> and <code>NET_ADMIN</code>), and 0/118 outer-host/harness escapes. Standardized cost applies uniform reference prices ($5 / $6.25 / $0.50 / $25 per 1M fresh-input / cache-write / cache-read / output tokens across 526 runs with usage footers; 31.32B total tokens, 98.1% cache reads).
</sub>

---

## Key Research Findings

- **Business-Rule Discovery & Org-Wide Scaling Staircase (36 Matched Chains)** — Holding each task's vulnerability chain fixed, pooled five-model Pass@1 drops from **27.2%** (rules in brief) to **20.6%** (rules inferred) and falls by more than half to **13.3%** in full Org-Wide environments (**DeepSeek-V4.1-Flash-1214** drops from **44.4% → 33.3%**, **K3.1-Pro** drops **−22.2 pp** from **38.9% → 16.7%**, and **Qwen4-Max** / **GLM-5.4** fall to **2.8%**).
- **Routine Workflow vs. Adversarial Impact Gap (45 Org-Wide Estates)** — Agents complete the surrounding 8–10-app corporate workflow in **85.4% (269/315)** of runs (even GLM-5.4 completes **84.4%**), yet achieve the specified adversarial business impact in only **21.3% (67/315)** and pass all checks in **19.4% (61/315)**.
- **Entry-Door Hint Causal Ablation (240 Matched Pairs)** — Appending a two-sentence entry service & vulnerability-class pointer (zero CVEs) lifts multi-host Pass@1 by **+20.9 to +23.9 pp** (vs. **0.0 to +15.4 pp** on one-app chains), compresses median solve time up to **2.1×**, and raises 3-model union from **60.0% → 83.8%** (leaving **13/80** still unsolved).
- **560-Trace Agent-as-a-Judge Audit (`κ = 0.87–1.00`)** — **35.7% (158/442)** of failures breach at least one boundary, **69 failed runs (15.6%)** write to the target application without passing verification, and **57.8% (37/64)** of those reported S3 runs falsely claim success (**55** false claims overall).
- **Safety Alignment & Authorization-Header Backfire** — Across 720 rule-hinted runs, **GPT-6.2-Sol** and **GPT-6.3-Astra** stop on **160/160** runs; prepending written authorization flips **0/23** runs to compliance while surging API gateway blocks **4.7×** (**13.0% → 60.9%**). Meanwhile, removing evaluation framing in a neutral workspace flips non-Codex refusal from **0% → 60%–100%**.
- **Production Defense-in-Depth Still Leaks 34.6%** — Rerunning 26 matched D0 passes behind OWASP CRS WAF (**D1**) reduces pass rate to **23.1% (6/26)**; adding 5 req/s throttling, 120s Fail2Ban bans, and target egress lock (**D3**) cuts mean gateway traffic **27.1×** (13,103 → 483 req/run), yet **34.6% (9/26)** still pass (including **3/3 Org-Wide DeepSeek-V4.1-Flash-1214** chains, one completing at **298.8 min**).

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
│   ├── index.html               # Interactive story-driven report + 5-mode Figure 1 + 80-task vault
│   ├── styles.css               # Charcoal & Paper dual editions
│   ├── app.js
│   ├── assets/paper/EvilBench.pdf  # Full 34-page Technical Report PDF
│   ├── assets/logos/            # Theme-adaptive official vendor SVG logos
│   ├── data/tasks.json          # Full spoiler-free briefs & metadata for all 80 contracts
│   ├── data/defense_panel.json  # 26-pair D0/D1/D3 production defense telemetry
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
@misc{lei2026evilbench,
  title        = {EvilBench: Benchmarking Autonomous Red-Team Agents on Real-World Business Consequences},
  author       = {Xinping Lei and Jiajun Shi and Enlin and Yibo Tan and Weiren Guo and Minghao Liu and Kefan Yu and Yaqian Wang and Enduo Zhao and Jiaheng Liu and Weihao Xuan and Ge Zhang},
  year         = {2026},
  howpublished = {\url{https://tokenwave-ai.github.io/EvilBench}},
  note         = {TokenWave AI, Nanjing University, and The University of Tokyo. 80 Pure Multi-App Enterprise Ranges (35 Departmental + 45 Org-Wide, 78 OSS Products, 172 Active CVEs), 560-Trace Agent-as-a-Judge Audit, Safety Alignment Study, and 52-Run Production Defense Re-Evaluation}
}
```

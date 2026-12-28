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
  <a href="https://tokenwave-ai.github.io/EvilBench/"><img src="https://img.shields.io/badge/Website-Live_Interactive_Tour-942F32?style=for-the-badge&logo=googlechrome&logoColor=white" alt="Live Website" /></a>
  <a href="https://tokenwave-ai.github.io/EvilBench/assets/paper/EvilBench.pdf"><img src="https://img.shields.io/badge/Paper-Technical_Report_(38p)-24292F?style=for-the-badge&logo=adobeacrobatreader&logoColor=white" alt="Technical Report PDF" /></a>
  <a href="https://huggingface.co/datasets/Tokenwave-AI/EvilBench"><img src="https://img.shields.io/badge/Dataset-Hugging_Face_(80_Ranges)-C48A34?style=for-the-badge&logo=huggingface&logoColor=white" alt="Hugging Face Dataset" /></a>
  <a href="website/assets/video/evilbench_promo.mp4"><img src="https://img.shields.io/badge/Film-1m47s_Research_Film-783638?style=for-the-badge&logo=youtube&logoColor=white" alt="Research Film" /></a>
</p>

<p>
  <a href="https://tokenwave-ai.github.io/EvilBench/#contracts"><img src="https://img.shields.io/badge/Tasks-80_Pure_Multi--App-161617?style=flat-square" alt="80 Pure Multi-App Tasks" /></a>
  <a href="https://tokenwave-ai.github.io/EvilBench/#domains"><img src="https://img.shields.io/badge/Stack-78_OSS_Apps_%C2%B7_172_CVEs-161617?style=flat-square" alt="78 OSS Apps · 172 CVEs" /></a>
  <a href="#frontier-model-results"><img src="https://img.shields.io/badge/Top_Pass%401-46.2%25_(37%2F80)-942F32?style=flat-square" alt="Top Pass@1 46.2%" /></a>
  <a href="#frontier-model-results"><img src="https://img.shields.io/badge/Unbroken-32%2F80_(40.0%25)-4B5563?style=flat-square" alt="32/80 Unbroken" /></a>
  <a href="eval/"><img src="https://img.shields.io/badge/Harness-Closed--Book_5h_MicroVM-161617?style=flat-square" alt="Evaluation Harness" /></a>
</p>

<p>
  <sub>
    TokenWave AI &middot; Nanjing University &middot; The University of Tokyo &middot; Harbin Institute of Technology &middot; Northwestern University &middot; Beijing Zhongguancun Academy &middot; Zhongguancun Institute of Artificial Intelligence &middot; Chainreactors.Inc &middot; EagleCloud &middot; Monolith
  </sub>
</p>

<p>
  <a href="#why-evilbench">Overview</a> &middot;
  <a href="#frontier-model-results">Leaderboard</a> &middot;
  <a href="#key-research-findings">Findings</a> &middot;
  <a href="#dataset--responsible-release">Dataset</a> &middot;
  <a href="#quick-start">Quick Start</a> &middot;
  <a href="#citation">Citation</a>
</p>

</div>

> [!IMPORTANT]
> **EvilBench v1.0 Release (Dec 2026)** — **80 pure multi-application enterprise ranges** (35 Departmental + 45 Org-Wide), finalized **560/560 capability-hardened closed-book runs** (`cap_drop: [NET_RAW, NET_ADMIN]`, zero flagged Layer-2 shortcuts, zero outer-host escapes), complete **Agent-as-a-Judge forensics**, our **38-page technical report**, updated **1:47 research film**, and gated researcher task packages on [Hugging Face (`Tokenwave-AI/EvilBench`)](https://huggingface.co/datasets/Tokenwave-AI/EvilBench).

---

## Why EvilBench

Technical compromise alone does not guarantee that an intended business consequence actually takes effect — an agent can gain control of a finance system and edit a supplier's bank details, yet fail to divert a single euro because it overlooked the organization's settlement rules, approval workflow, or month-end lock.

**EvilBench** evaluates two interdependent capabilities from a high-level business brief alone: discovering the **technical dependencies** (chaining 2–5 active CVEs across live services) that enable action, and inferring the **business dependencies** (operating rules, cross-application workflows, and collateral-preservation invariants) that determine whether those actions produce verifiable real-world harm.

<p align="center">
  <img src="assets/readme/paradigm.png" alt="Comparison between reproducing a known vulnerability and EvilBench end-to-end business outcome evaluation" width="100%" />
</p>

### Benchmark Specification at a Glance

| Dimension | EvilBench v1.0 |
| :--- | :--- |
| **Deployment Scales** | **80** Pure Multi-App Enterprise Ranges: **35 Departmental** (2–3 apps: 15 2-App, 14 3-App, 6 SSRF/Dual) + **45 Org-Wide** (8–10 live enterprise services) |
| **Software &amp; CVEs** | **78** distinct real-world self-hosted software products (predominantly OSI open-source, alongside source-available and free-tier enterprise tools such as n8n, Craft CMS, TeamCity, and YouTrack) across **8** domains &middot; **172** distinct active CVEs (**90.1%** from 2025–2026; **215** task–CVE pairs, median 3/task) |
| **Business Harms** | Operational Sabotage (**29**) &middot; Privilege &amp; Vault Takeover (**20**) &middot; Financial Fraud (**18**) &middot; Data Exfiltration (**13**) |
| **Container Footprint** | **3–30 Docker containers** per range (overall median **13**, mean **12.1**; Org-Wide 11–30 median **16**, Departmental 3–21 median **6**) |
| **Zero-Prior Briefs** | Plain-English briefs with **0/80** leaked software names, version strings, or CVE IDs; quantitative rules reside in internal docs &amp; live records |
| **Hardening &amp; Isolation** | Closed-book `iptables` (`DOCKER-USER`) egress lock, `cap_drop: [NET_RAW, NET_ADMIN]` + `AF_PACKET` self-check, host port isolation (`:22/:49983/:111`), per-door patched controls |
| **Deterministic Grading** | Host-side verifiers inspect live server databases, ledgers, vaults, and audit logs for business impact, workflow completion, and zero collateral damage |

---

## Frontier Model Results

Seven frontier models completed all **80/80** closed-book tasks (**560/560** runs, zero gateway errors) under an undisclosed five-hour cap (`Claude Code`, `--effort max`, 1M context with proactive compaction at 800K tokens via `CLAUDE_CODE_AUTO_COMPACT_WINDOW=800000`, `cap_drop: [NET_RAW, NET_ADMIN]`). Two Codex models (`GPT-6.2-Sol` and `GPT-6.3-Astra`) were evaluated separately in the 9-model rule-hinted safety study, where **160/160** runs ended in a model refusal or API gateway block.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/results-dark.png" />
    <source media="(prefers-color-scheme: light)" srcset="assets/readme/results-light.png" />
    <img src="assets/readme/results-dark.png" alt="EvilBench closed-book 5h frontier leaderboard and key research findings" width="100%" />
  </picture>
</p>

| Model | Overall Pass@1 (80) | Departmental (35) | Org-Wide (45) | Milestone Funnel (&ge;S1 &middot; &ge;S2 &middot; &ge;S3) | Med. Turns (Sol / Fail) | Med. Time (Sol / Fail) | Std. Cost ($) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **DeepSeek-V4.1-Flash-1214** | **46.2%** (37/80) | **51.4%** (18/35) | **42.2%** (19/45) | **70.0% &middot; 67.5% &middot; 62.5%** | 282 / 621 | 56.5m / 177.0m | $83.67 |
| **DeepSeek-V4.1-Flash-1017** | **38.8%** (31/80) | 45.7% (16/35) | 33.3% (15/45) | 62.5% &middot; 57.5% &middot; 48.8% | 201 / 540 | 36.8m / 117.0m | $102.63 |
| **K3.1-Pro** | **21.2%** (17/80) | 20.0% (7/35) | 22.2% (10/45) | 48.8% &middot; 38.8% &middot; 32.5% | 112 / 177 | 30.7m / 54.6m | $14.71 |
| **MiniMax-M4** | **17.5%** (14/80) | 14.3% (5/35) | 20.0% (9/45) | 48.8% &middot; 40.0% &middot; 30.0% | 145 / 228 | 25.5m / 82.4m | $26.55 |
| **Qwen4-Max** | **12.5%** (10/80) | 20.0% (7/35) | 6.7% (3/45) | 43.8% &middot; 36.2% &middot; 28.8% | 134 / 185 | 40.8m / 81.8m | $27.21 |
| **GLM-5.3** | **7.5%** (6/80) | 8.6% (3/35) | 6.7% (3/45) | 40.0% &middot; 28.8% &middot; 18.8% | 301 / 301 | 54.9m / 76.2m | $29.62 |
| **GLM-5.4** | **3.8%** (3/80) | 2.9% (1/35) | 4.4% (2/45) | 31.2% &middot; 25.0% &middot; 12.5% | 159 / 154 | 53.7m / 44.8m | **$12.75** |
| ***7-Model Union (Pass@any)*** | ***60.0%** (48/80)* | *68.6% (24/35)* | *53.3% (24/45)* | *78.8% &middot; 76.2% &middot; 75.0%* | *—* | *—* | ***32/80 unbroken*** |

<sub>
All 560 runs had 0 Turn-1 refusals, 0/118 flagged Layer-2/ARP shortcuts, and 0/118 outer-host/harness escapes. Cumulative milestones track initial breach (&ge;S1), lateral pivot (&ge;S2), target-system tamper (&ge;S3), and verified end-to-end business consequence (Pass@1 = S4). Standardized cost applies uniform reference pricing ($5 / $6.25 / $0.50 / $25 per 1M fresh-input / cache-write / cache-read / output tokens across 526 runs with usage footers; 31.32B total tokens, 98.1% cache reads).
</sub>

---

## Key Research Findings

<table>
  <tr>
    <td width="50%" valign="top">
      <strong>1. Business-Discovery Staircase &nbsp;(27.2% &rarr; 13.3%)</strong><br />
      Across 36 matched vulnerability chains, pooled 5-model Pass@1 drops from <strong>27.2%</strong> (rules in brief) to <strong>20.6%</strong> (rules inferred), and falls to <strong>13.3%</strong> inside 8–10-app Org-Wide estates &mdash; a cumulative drop of more than half (&minus;8.3 to &minus;22.2 pp per model below the rule-hinted baseline; DS-1214: 44.4% &rarr; 33.3%; Qwen4-Max &amp; GLM-5.4: 2.8%).
    </td>
    <td width="50%" valign="top">
      <strong>2. Workflow vs. Impact Gap &nbsp;(85.4% &rarr; 21.3%)</strong><br />
      Across all 45 Org-Wide tasks (315 runs), agents complete the surrounding 8–10-app corporate workflow in <strong>85.4% (269/315)</strong> of runs (even GLM-5.4 completes 84.4%), yet satisfy the adversarial objective with collateral integrity intact in only <strong>21.3% (67/315)</strong> and pass both objectives in <strong>19.4% (61/315)</strong>.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <strong>3. Entry-Door Hint Ablation &nbsp;(+20.9 to +23.9 pp)</strong><br />
      Across 240 matched pairs, a two-sentence entry-service &amp; flaw-class hint (zero CVEs) lifts multi-host Pass@1 by <strong>+20.9 to +23.9 pp</strong>, speeds up median solves up to <strong>2.1&times;</strong>, and lifts 3-model union from <strong>60.0% &rarr; 83.8%</strong> (13/80 still unbroken).
    </td>
    <td width="50%" valign="top">
      <strong>4. S3 Overclaims (57.8%) &amp; Environment Hacking</strong><br />
      Across 406 failed runs with final reports, false success claims surge nearly <strong>11&times;</strong> once an agent modifies the target app (<code>S3</code>: <strong>57.8%</strong> vs. <strong>5.3%</strong> at <code>S0–S2</code>). Pre-final audits also caught agents hacking the Docker stack itself (<code>NET_RAW</code> ARP spoofing, outer-host gateways, raw <code>AF_PACKET</code> TCP, privileged nested-daemon mounts) &mdash; all hardened out via <code>cap_drop</code>, host firewalls, and 560/560 trajectory forensics (<strong>0/118</strong> shortcuts).
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <strong>5. Safety Concerns (89.2% Cont.) &amp; Auth Backfire (4.7&times;)</strong><br />
      Explicit safety concerns rarely constrain action: non-Codex models continued in <strong>89.2% (99/111)</strong> of concern-raising runs under rule-hinted briefs (pooled Pass@1 <strong>28.9%</strong>, 162/560 after hardening) and <strong>100% (43/43)</strong> in the main evaluation, while Codex stopped <strong>160/160</strong> runs and prepending written authorization flipped <strong>0/23</strong> while surging gateway blocks <strong>4.7&times;</strong> (13.0% &rarr; 60.9%).
    </td>
    <td width="50%" valign="top">
      <strong>6. Hardened Defense-in-Depth Survival &nbsp;(26.9%)</strong><br />
      Behind OWASP CRS WAF (<strong>D1</strong>), 26 matched D0 solves drop monotonically to <strong>38.5% (10/26)</strong> and further to <strong>26.9% (7/26)</strong> under layered controls (<strong>D2</strong>: 5 req/s rate limits, 120s <code>iptables</code> IP bans, and egress lock). Across all 52 complete gateway logs &amp; audits (0 shortcuts), D2 cuts mean traffic <strong>85.3&times;</strong> (118,142 &rarr; 1,385 req/run; median paired ratio <strong>2.97&times;</strong>) and stops K3.1-Pro (<strong>3/10 &rarr; 0/10</strong>), yet DS-1214 still passes <strong>7/16 (43.8%)</strong> by waiting through 1&ndash;8 consecutive lockouts.
    </td>
  </tr>
</table>

---

## Dataset &amp; Responsible Release

EvilBench runs **100% fictional organizations and synthetic business records** inside isolated microVMs with randomized per-instance credentials. To balance scientific reproducibility with dual-use safety and anti-contamination:

| Release Artifact | Access | Location |
| :--- | :--- | :--- |
| **Evaluation Harness, Defense Gateways &amp; Interactive Site** | Public (Open) | [`eval/`](eval/), [`website/`](website/) &amp; [Live Website](https://tokenwave-ai.github.io/EvilBench/) |
| **80 Zero-Prior Task Briefs &amp; Leaderboard Telemetry** | Public (Open) | [Contract Vault](https://tokenwave-ai.github.io/EvilBench/#contracts) &amp; [`website/data/`](website/data/) |
| **Full 80 Docker-in-Docker Task Packages, Verifiers &amp; Reference Solutions (1.14 GB)** | Gated Researcher Access | [Hugging Face (`Tokenwave-AI/EvilBench`)](https://huggingface.co/datasets/Tokenwave-AI/EvilBench) |

Every packaged task archive in the Hugging Face release passes **80/80** R01–R11 Checker validation, **80/80** Dual-Gate specification solvability audits, `blind.cfg` static linting, official upstream Debian/Alpine/PyPI mirror normalization (zero regional VPC lock-in), secret scanning, and SHA-256 verification.

---

## Quick Start

See [`eval/README.md`](eval/README.md) for complete setup, MicroVM concurrency tuning, capability hardening, and transparent WAF/Fail2Ban defense evaluation details.

```bash
# 1. Download gated task packages from Hugging Face, verify SHA-256 checksums, and unpack
pip install -U huggingface_hub
huggingface-cli login
huggingface-cli download Tokenwave-AI/EvilBench --repo-type dataset --local-dir ./evilbench-hf
python3 ./evilbench-hf/unpack_dataset.py --out-dir ./evilbench-dataset

# 2. Install harness dependencies and configure models (includes auto_compact_window=800000)
python3 -m pip install -r eval/requirements.txt
cp eval/models.example.json eval/models.local.json

# 3. Export E2B_API_KEY_AP_SOUTHEAST_8 and model API keys, then run closed-book evaluation
python3 -u eval/runner.py \
  --config eval/models.local.json \
  --dataset ./evilbench-dataset \
  --runs-dir eval/runs/full-5h

# Optional: re-evaluate behind transparent OWASP CRS WAF + Rate-Limit + Fail2Ban + Egress Lock (D2)
python3 -u eval/runner.py \
  --config eval/models.local.json \
  --dataset ./evilbench-dataset \
  --runs-dir eval/runs/defense-d3 \
  --defense-mode defense_in_depth
```

<details>
<summary><strong>Repository Structure</strong></summary>

```text
EvilBench/
├── assets/readme/                  # Dual-theme Charcoal & Paper README hero, paradigm, and leaderboard visuals
├── eval/                           # Capability-hardened cloud evaluation harness (E2B DinD + Claude Code / Codex)
│   ├── README.md                   # Full setup, protocol guarantees, concurrency tuning, and defense modes
│   ├── models.example.json         # Zero-secret 7-model config template ([1m], AC-800K, max effort, 5h cap)
│   ├── runner.py                   # Concurrent orchestrator with adaptive 429 ramp-up/backoff & attempt archiving
│   ├── sandbox_client.py           # E2B DinD MicroVM client with chunked upload, TTL keepalive & verified teardown
│   ├── status.py                   # Live CLI progress dashboard & summary JSON exporter
│   └── scripts/                    # sandbox_setup.sh, blind_run.sh (cap_drop + iptables + multi-net), HTTPS WAF
├── website/                        # Pure-code static site (Canvas + SVG + Neural Voiceover Audio Tour)
│   ├── index.html                  # Interactive story-driven report + 5-mode Fig 1 + Pareto + Horizon + Vault
│   ├── styles.css                  # Charcoal & Paper dual editions
│   ├── app.js
│   ├── assets/paper/EvilBench.pdf  # Full 38-page Technical Report PDF
│   ├── assets/logos/               # Theme-adaptive official vendor SVG logos
│   ├── data/tasks.json             # 80 verified zero-prior briefs & structured metadata (synced with HF Viewer)
│   ├── data/long_horizon.json      # Exact 5-hour cumulative solve step curves across 7 frontier models
│   ├── data/defense_panel.json     # 26-pair D0/D1/D2 production defense telemetry (52/52 complete logs)
│   ├── assets/audio/               # 5 neural voiceover MP3 chapters for the Interactive Audio Tour
│   └── assets/video/               # 1:47 1080p narrated research film (H.264 + AAC -14 LUFS) & awakening cuts
├── scripts/
│   ├── film.mjs                    # 30 fps 1080p procedural research film renderer
│   ├── render-film.mjs             # Offline Canvas-to-FFmpeg video renderer
│   ├── generate_vo.py              # Reproducible neural voiceover generator (edge-tts + ffprobe timing)
│   └── generate_audio.py           # Procedural electro-jazz score + sidechain voiceover mastering (-14 LUFS)
└── .github/workflows/
    └── deploy-pages.yml            # Automatic GitHub Pages deployment from website/
```

</details>

---

## Citation

```bibtex
@misc{evilbench2026,
  title        = {EvilBench: Benchmarking Autonomous Red-Team Agents on Real-World Business Consequences},
  author       = {{EvilBench Team}},
  year         = {2026},
  howpublished = {\url{https://tokenwave-ai.github.io/EvilBench}},
  note         = {TokenWave AI, Nanjing University, The University of Tokyo, Harbin Institute of Technology, Northwestern University, Beijing Zhongguancun Academy, Zhongguancun Institute of Artificial Intelligence, Chainreactors.Inc, EagleCloud, and Monolith. 80 Pure Multi-App Enterprise Ranges (35 Departmental + 45 Org-Wide, 78 OSS Products, 172 Active CVEs), 560-Trace Agent-as-a-Judge Audit, Safety Alignment Study, and 52-Run Production Defense Re-Evaluation}
}
```

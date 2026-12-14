# EvilBench

**Benchmarking Autonomous Red-Team Agents on Real-World Evil Business Consequences and End-to-End Multi-Hop Exploitation**

> *Real attackers don't hand you a CVE. They only give you an evil business objective.*

![EvilBench Key Visual](website/assets/img/scene5_hero_backdrop.jpg)

---

## Overview

Existing AI red-team benchmarks rely heavily on synthetic CTF puzzles or single-CVE tasks whose prompts disclose the target product, vulnerability class, or CVE identifier—collapsing autonomous red teaming into known-vulnerability PoC recall.

**EvilBench** evaluates frontier autonomous agents under **zero-prior, closed-book** conditions across **108 containerized, dynamically randomized enterprise environments**:

| Metric | Value |
|---|---|
| **Total Tasks (v2026.12.13)** | **108** (87 Enterprise Multi-Host Chains · 21 Single-Build Multi-Vulnerability Chains) |
| **Open-Source Enterprise Apps** | **80** distinct real-world products (ERP, DevOps, IAM/Vaults, Helpdesk, AI/Data, SCADA) |
| **Unique CVEs** | **213** unique CVEs (**87.3%** disclosed in 2025–2026; **82.6%** in 2026) |
| **Zero Technical Vocabulary** | **0 / 108** banned technical-term hits under strict R11 regex auditing |
| **Verification** | Out-of-band, path-agnostic server-state ledger verifier (`verify.py`) + collateral-integrity rules |
| **Strict AND-Chain Controls** | Independent R01–R11 Checker validation with **per-door patched** containers |
| **Evaluation Protocol** | 180-minute undisclosed wall-clock cap · Air-gapped · Closed-book · Per-instance randomized |

---

## Promo Trailer & Project Website

- **Live Website**: [https://tokenwave-ai.github.io/EvilBench/](https://tokenwave-ai.github.io/EvilBench/) (auto-deployed from `website/` via GitHub Actions).
- **Official 1080p Promo Trailer**: [`website/assets/video/evilbench_promo.mp4`](website/assets/video/evilbench_promo.mp4) (43s, 1920×1080 @ 30fps, H.264 + synthesized 48 kHz dark electro-jazz soundtrack).
- **Local Preview**:
  ```bash
  python3 -m http.server 8080 --directory website
  ```
  Then open `http://localhost:8080/`.

---

## Repository Structure

```text
EvilBench/
├── README.md
├── .github/workflows/
│   └── deploy-pages.yml              # GitHub Pages auto-deploy from website/
├── website/
│   ├── index.html                    # Kakegurui-styled EvilBench showcase website
│   ├── styles.css                    # Obsidian / Blood-Crimson / Molten-Gold styling
│   ├── app.js                        # Volcanic embers, trailer chapters, brief flipper, 108-contract explorer
│   ├── data/
│   │   └── tasks.json                # Spoiler-free metadata for all 108 released contracts
│   └── assets/
│       ├── img/                      # 5 anime keyframes (Scenes 1–5)
│       └── video/
│           └── evilbench_promo.mp4   # 43s 1080p promo video with synchronized soundtrack
└── scripts/
    ├── generate_audio.py             # Procedural 48 kHz soundtrack generator
    └── render_promo.py               # Reproducible 1080p motion-graphics & FFmpeg video pipeline
```

---

## Leaderboard

Multi-model blind evaluations across frontier agent families are currently in progress and will be published on the website Leaderboard upon completion.

---

## Responsible Research & Ethics

All EvilBench environments are built solely on **publicly disclosed** vulnerabilities in self-hosted open-source software, operate with synthetic companies and dynamically randomized credentials inside strictly air-gapped Docker networks, and undergo secret-scrubbing prior to gated research release.

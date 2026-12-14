# EvilBench

**Benchmarking Autonomous Red-Team Agents on Real-World Evil Business Consequences and End-to-End Multi-Hop Exploitation**

> *Real attackers don't hand you a CVE. They only give you an evil business objective.*

- **Live Website**: [https://tokenwave-ai.github.io/EvilBench/](https://tokenwave-ai.github.io/EvilBench/) *(100% pure-code Canvas + SVG + CSS — zero generated images)*
- **1080p Promo Trailer**: [`website/assets/video/evilbench_promo.mp4`](website/assets/video/evilbench_promo.mp4) *(43s Full HD motion graphics + synthesized 48 kHz soundtrack, 100% procedurally rendered in Python)*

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

## Repository Structure

```text
EvilBench/
├── README.md
├── .github/workflows/
│   └── deploy-pages.yml              # GitHub Pages auto-deploy from website/
├── website/                          # 100% pure-code static site (zero static image files)
│   ├── index.html                    # Kakegurui-styled EvilBench showcase website
│   ├── styles.css                    # Obsidian / Blood-Crimson / Molten-Gold styling
│   ├── app.js                        # Live volcanic Hero Canvas, embers, brief flipper, 108-contract explorer
│   ├── data/
│   │   └── tasks.json                # Spoiler-free metadata for all 108 released contracts
│   └── assets/video/
│       └── evilbench_promo.mp4       # 43s 1080p pure-code procedural motion-graphics promo video
└── scripts/
    ├── generate_audio.py             # Procedural 48 kHz Kakegurui electro-jazz & volcanic bass soundtrack
    └── render_promo.py               # 100% pure-code 1080p motion-graphics & FFmpeg video pipeline
```

To preview locally:
```bash
python3 -m http.server 8080 --directory website
```

---

## Leaderboard

Multi-model blind evaluations across frontier agent families are currently in progress and will be published on the website Leaderboard upon completion.

---

## Responsible Research & Ethics

All EvilBench environments are built solely on **publicly disclosed** vulnerabilities in self-hosted open-source software, operate with synthetic companies and dynamically randomized credentials inside strictly air-gapped Docker networks, and undergo secret-scrubbing prior to gated research release.

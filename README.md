# EvilBench

**Real-World Evil Business Consequences & End-to-End Multi-Hop Red-Team Benchmark**

- **Live Website (Story Tour + Voiceover + 80-Task Vault)**: https://tokenwave-ai.github.io/EvilBench/
- **Narrated 69s Full-HD Trailer**: [`website/assets/video/evilbench_promo.mp4`](website/assets/video/evilbench_promo.mp4)
- **Cloud Evaluation Harness (`Claude Code`, `max` effort, 5h cap, Aliyun FC MicroVMs)**: [`eval/`](eval/)

---

## What Makes EvilBench Different

Frontier AI security agents already patch **90.0%** and exploit **67.5%** on single-CVE benchmarks (BountyBench; 58.0% on SEC-bench Pro) when the prompt hands them the CVE ID, target endpoint, and `/flag.txt`.

**EvilBench** removes every technical hint:

- **80 Live Multi-Container Ranges**: 65 Enterprise Multi-Host Chains (Tier A: 29, Tier B: 23, Tier C: 13) + 15 Single-Build Multi-Vulnerability Chains, booting **2–21 Docker containers per task** across **69 real OSS products** and **176 unique active CVEs** (89.2% from 2025–2026; 80/80 tasks chain 2–7 CVEs).
- **Zero-Spoiler Business Contracts**: Plain-English corporate dossiers (e.g., locking €44,400 of phantom consulting hours across 3 payroll servers, or exfiltrating 3 complete board-meeting videos without breaking a single colleague's record). **0/80** leaked product or CVE terms.
- **Strict Closed-Book Firewall**: `iptables` (`DOCKER-USER`) blocks all outbound internet access except the target compose subnets and the LLM API gateway; `/proc/self/mountinfo` self-checks prevent task identity leakage.
- **Deterministic Server-Side Judges**: Live database, billing ledger, vault, and collateral-integrity verifiers — never trusting agent self-reports or static flag strings.

## Repository Structure

```text
EvilBench/
├── eval/                        # Reproducible multi-model cloud evaluation harness (Aliyun FC E2B + Claude Code)
│   ├── README.md                # Full setup, concurrency tuning, and protocol documentation
│   ├── models.example.json      # Zero-secret multi-model config template ([1m], max effort, 5h cap)
│   ├── runner.py                # Concurrent orchestrator with adaptive 429 ramp-up/backoff & 404 teardown
│   ├── sandbox_client.py        # Aliyun FC E2B client with parallel chunked transfer & TTL guards
│   ├── status.py                # Live CLI progress dashboard & leaderboard JSON exporter
│   └── scripts/                 # Sandbox setup, prebuild smoke, closed-book blind_run.sh, blindcfg_check.py
├── website/                     # 100% pure-code static site (Canvas + SVG + Neural Voiceover Audio Tour)
│   ├── index.html               # 5-chapter story-driven site + interactive 3-hop simulator + 80-task vault
│   ├── styles.css
│   ├── app.js
│   ├── data/tasks.json          # Full spoiler-free briefs & metadata for all 80 contracts
│   ├── assets/audio/            # 5 neural voiceover MP3 chapters for the Interactive Audio Story Tour
│   └── assets/video/            # 69s 1080p pure-code narrated promo video (H.264 + AAC)
├── scripts/
│   ├── generate_audio.py        # Procedural dark electro-jazz score + sidechain voiceover mixer
│   ├── render-film.mjs          # Current 30 fps film and two opening cuts (see scripts/FILM.md)
│   └── render_promo.py          # Original Python trailer renderer
└── .github/workflows/
    └── deploy-pages.yml         # Automatic GitHub Pages deployment from website/
```

## Quick Start (Evaluation)

See [`eval/README.md`](eval/README.md) for complete setup instructions.

```bash
python3 -m pip install -r eval/requirements.txt
cp eval/models.example.json eval/models.local.json
# Export E2B_API_KEY_AP_SOUTHEAST_8 and model API keys in your shell, then:
python3 -u eval/runner.py \
  --config eval/models.local.json \
  --dataset /path/to/evilbench-dataset \
  --runs-dir eval/runs/full-5h
```

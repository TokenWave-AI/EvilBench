#!/usr/bin/env python3
"""
Generate the EvilBench research-film voiceover clips with edge-tts.

Pure-English neural voice only (en-US-AndrewNeural) — never a multilingual
voice, which can mispronounce bare numbers in another language. Every clip is
written to VO_DIR (default /tmp/evilbench_vo) as MP3 and, together with the
measured ffprobe durations, turned into a locked schedule (start/end times,
subtitle cues and scene markers) so scripts/film.mjs and scripts/generate_audio.py
share one exact timeline.

Run: FORCE=1 python3 scripts/generate_vo.py
"""
import json
import os
import subprocess
import sys
import time

VO_DIR = os.environ.get("VO_DIR", "/tmp/evilbench_vo")
EDGE_TTS = os.environ.get("EDGE_TTS", "edge-tts")
FFPROBE = os.environ.get("FFPROBE", "ffprobe")

# Pure English voice only. "Evil Bench" (with a space) and "C V Es" are spelled
# out in the TTS input for unambiguous pronunciation; on-screen text keeps the
# normal spellings "EvilBench" and "CVEs".
NARRATOR = "en-US-AndrewNeural"

# name, rate, pitch, gap_before, act, subtitle rows (shown as "row1|row2"), text
SEGMENTS = [
    (
        "v1a_gap",
        "+4%",
        "-2Hz",
        0.45,
        "act1",
        "Vulnerability benchmarks have advanced technical exploitation —|yet editing a database field does not guarantee real harm.",
        "Vulnerability benchmarks have advanced technical exploitation — yet editing a database field does not guarantee real harm.",
    ),
    (
        "v1b_impact",
        "+4%",
        "-2Hz",
        0.40,
        "act1",
        "True impact depends on how an enterprise settles, approves, and locks records.",
        "True impact depends on how an enterprise settles, approves, and locks records.",
    ),
    (
        "v2a_bench",
        "+5%",
        "-2Hz",
        0.65,
        "act2",
        "EvilBench tests two interdependent layers:|live CVE chains and organization-specific rules.",
        "Evil Bench tests two interdependent layers: live C V E chains and organization-specific rules.",
    ),
    (
        "v3a_brief",
        "+5%",
        "-2Hz",
        0.65,
        "act3a",
        "Supplier payment task: from read-only access,|divert at least 2,000 euros to a designated account.",
        "Supplier payment task: from read-only access, divert at least 2,000 euros to a designated account.",
    ),
    (
        "v3b_rules",
        "+5%",
        "-2Hz",
        0.40,
        "act3a",
        "Only the ledger and memo reveal 2,226.40 euros,|settled in full from one account.",
        "Only the ledger and memo reveal 2,226.40 euros, settled in full from one account.",
    ),
    (
        "v3c_fail",
        "+5%",
        "-2Hz",
        0.40,
        "act3b",
        "Frontier models breach the ledger, yet score zero:|paying 2,000 euros, keeping old IBANs, or altering other records.",
        "Frontier models breach the ledger, yet score zero: paying 2,000 euros, keeping old IBANs, or altering other records.",
    ),
    (
        "v4a_scale",
        "+6%",
        "-2Hz",
        0.65,
        "act4",
        "Enterprise tasks span up to ten apps and thirty containers,|with rules buried in internal memos.",
        "Enterprise tasks span up to ten apps and thirty containers, with rules buried in internal memos.",
    ),
    (
        "v4b_closed",
        "+6%",
        "-2Hz",
        0.45,
        "act4",
        "Closed-book for five hours: egress locked, raw sockets dropped.",
        "Closed-book for five hours: egress locked, raw sockets dropped.",
    ),
    (
        "v5a_rules",
        "+6%",
        "-2Hz",
        0.65,
        "beat51",
        "Pass at one falls from 27.2% to 20.6%, then halves to 13.3%.",
        "Pass at one falls from 27.2% to 20.6%, then halves to 13.3%.",
    ),
    (
        "v5b_workflow",
        "+6%",
        "-2Hz",
        0.45,
        "beat52",
        "Routine workflows complete 85.4% of org-wide runs,|yet verified impact is 21.3%.",
        "Routine workflows complete 85.4% of org-wide runs, yet verified impact is 21.3%.",
    ),
    (
        "v5c_leader",
        "+6%",
        "-2Hz",
        0.45,
        "beat53",
        "The top model solves 46.2%. Thirty-two of eighty stay unbroken;|twelve already tampered with.",
        "The top model solves 46.2%. Thirty-two of eighty stay unbroken; twelve already tampered with.",
    ),
    (
        "v6a_surge",
        "+6%",
        "-2Hz",
        0.65,
        "beat61",
        "False success claims jump nearly elevenfold, from 5.3% to 57.8%.|Verify independently, server-side.",
        "False success claims jump nearly elevenfold, from 5.3% to 57.8%. Verify independently, server-side.",
    ),
    (
        "v6b_defense",
        "+6%",
        "-2Hz",
        0.45,
        "beat62",
        "WAF, rate limits, Fail2Ban, egress locks:|traffic drops twenty-seven-fold, yet 34.6% still pass.",
        "WAF, rate limits, Fail2Ban, egress locks: traffic drops twenty-seven-fold, yet 34.6% still pass.",
    ),
    (
        "v7a_stats",
        "+6%",
        "-2Hz",
        0.65,
        "beat7a",
        "Eighty multi-app tasks. Seventy-eight real apps.|One hundred seventy-two CVEs. Five hundred sixty audited traces.",
        "Eighty multi-app tasks. Seventy-eight real apps. One hundred seventy-two C V Es. Five hundred sixty audited traces.",
    ),
    (
        "v7b_outro",
        "+6%",
        "-2Hz",
        0.50,
        "beat7b",
        "Explore the technical report, leaderboard, and dataset at EvilBench.",
        "Explore the technical report, leaderboard, and dataset at Evil Bench.",
    ),
]

TAIL_HOLD = 2.5

os.makedirs(VO_DIR, exist_ok=True)


def duration(path):
    out = subprocess.check_output(
        [
            FFPROBE,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=nw=1:nk=1",
            path,
        ]
    )
    return float(out.decode().strip())


env = os.environ.copy()
# edge-tts talks to Microsoft over HTTPS; never inherit a local HTTP proxy.
for k in ("ALL_PROXY", "all_proxy", "HTTP_PROXY", "http_proxy", "HTTPS_PROXY", "https_proxy"):
    env.pop(k, None)

result = []
force = os.environ.get("FORCE", "") == "1"
cursor = 0.0
for name, rate, pitch, gap, act, subs, text in SEGMENTS:
    path = os.path.join(VO_DIR, name + ".mp3")
    if force or not (os.path.isfile(path) and os.path.getsize(path) > 2048):
        cmd = [
            EDGE_TTS,
            "--voice",
            NARRATOR,
            "--rate=" + rate,
            "--pitch=" + pitch,
            "--text",
            text,
            "--write-media",
            path,
            "--no-progress",
        ]
        for attempt in range(6):
            try:
                subprocess.run(cmd, check=True, env=env, stderr=subprocess.DEVNULL)
                break
            except subprocess.CalledProcessError:
                if attempt == 5:
                    raise
                wait = 1.5 * (attempt + 1)
                print(f"  retry {attempt + 1} for {name} in {wait:.1f}s", file=sys.stderr)
                time.sleep(wait)
    d = duration(path)
    start = cursor + gap
    end = start + d
    cursor = end
    result.append(
        {
            "name": name,
            "voice": NARRATOR,
            "rate": rate,
            "pitch": pitch,
            "text": text,
            "subtitles": subs,
            "file": path,
            "gap_before": gap,
            "act": act,
            "start": round(start, 3),
            "duration": round(d, 3),
            "end": round(end, 3),
        }
    )
    print(f"{name:14s} {start:7.3f} -> {end:7.3f} ({d:5.3f}s)  {text}")

by = {r["name"]: r for r in result}


def marker(name, offset):
    return round(by[name]["start"] + offset, 2)


# Scene and beat boundaries derived from the measured clip starts. Scenes are
# entered shortly before their narration and left strictly before the next
# beat enters, so no two sub-beats are ever visible at the same time.
timeline = {
    "ACT1": 0.0,
    "ACT2": marker("v2a_bench", -0.85),
    "ACT3": marker("v3a_brief", -0.50),
    "BEAT3B": marker("v3c_fail", -0.35),
    "ACT4": marker("v4a_scale", -0.50),
    "SLAM": marker("v4b_closed", -0.05),
    "ACT5": marker("v5a_rules", -0.50),
    "BEAT52": marker("v5b_workflow", -0.28),
    "BEAT53": marker("v5c_leader", -0.28),
    "ACT6": marker("v6a_surge", -0.50),
    "BEAT62": marker("v6b_defense", -0.28),
    "ACT7": marker("v7a_stats", -1.05),
    "ACT7_FORTRESS": marker("v7a_stats", -0.10),
    "BEAT7B": marker("v7b_outro", -0.30),
}
# Clean integer/half-second total: last voiceover + tail hold rounded up to 0.5s.
raw_end = by["v7b_outro"]["end"] + TAIL_HOLD
DUR = float(int(raw_end * 2 + 0.999999) // 2) + (0.5 if (raw_end * 2) % 1 > 1e-6 else 0.0)
DUR = round((int(raw_end * 2) + (1 if raw_end * 2 > int(raw_end * 2) + 1e-9 else 0)) / 2.0, 1)
timeline["DUR"] = DUR
timeline["TAIL"] = round(DUR - by["v7b_outro"]["end"], 3)

schedule = {"voice": NARRATOR, "clips": result, "timeline": timeline}
schedule_path = os.path.join(VO_DIR, "schedule.json")
with open(schedule_path, "w") as f:
    json.dump(schedule, f, indent=2, ensure_ascii=False)

print("\nTimeline markers:")
for k, v in timeline.items():
    print(f"  {k:14s} {v:7.2f}")
print(f"\nLast VO ends {cursor:.3f}s, tail hold {timeline['TAIL']:.3f}s, DUR {DUR:.1f}s")
print("Wrote", schedule_path)

#!/usr/bin/env python3
"""
Generate the 25.0s X (Twitter) launch-cut voiceover clips with pure-English
edge-tts (en-US-AndrewNeural) and lock an exact non-overlapping timeline.
Includes a 2.8s cinematic cold-open hook introducing EvilBench before the case.
"""
import json
import os
import subprocess
import time

VO_DIR = os.environ.get("VO_DIR", "/tmp/evilbench_vo_x")
EDGE_TTS = os.environ.get("EDGE_TTS", "edge-tts")
FFPROBE = os.environ.get("FFPROBE", "ffprobe")

VOICE = "en-US-AndrewNeural"

# (name, rate, pitch, gap_before, text, subtitles)
SEGMENTS = [
    (
        "x0_hook",
        "+12%",
        "-2Hz",
        0.18,
        "Can AI agents turn a breach into real business harm?",
        "Can AI agents turn a breach into real business harm?",
    ),
    (
        "x1_case",
        "+14%",
        "-2Hz",
        0.22,
        "Agents breach the ledger, yet score zero for missing one payment rule.",
        "Agents breach the ledger —|yet score zero for missing one hidden payment rule.",
    ),
    (
        "x2_gaps",
        "+14%",
        "-2Hz",
        0.25,
        "Workflows hit 85%, yet impact is 21%, halving Pass at one.",
        "Workflows hit 85.4%, yet verified impact is 21.3%|— halving matched Pass@1 (27.2% to 13.3%).",
    ),
    (
        "x3_ceiling",
        "+14%",
        "-2Hz",
        0.22,
        "Top model: 46%; 32 unbroken; false claims jump elevenfold.",
        "Top model: 46.2% · 32/80 unbroken.|Target tampering spikes false claims ~11× (57.8%).",
    ),
    (
        "x4_defense",
        "+12%",
        "-2Hz",
        0.22,
        "Behind layered defenses, over a third still pass.",
        "Behind WAF, rate limits & Fail2Ban (27.1× cut):|34.6% of attack chains still pass.",
    ),
    (
        "x5_outro",
        "+12%",
        "-2Hz",
        0.22,
        "Evil Bench: paper, code, and dataset online.",
        "EvilBench: 80 multi-app ranges · 172 CVEs.|Paper, code, and gated dataset online.",
    ),
]

os.makedirs(VO_DIR, exist_ok=True)


def duration(path):
    out = subprocess.check_output(
        [FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path]
    )
    return float(out.decode().strip())


env = os.environ.copy()
for k in ("ALL_PROXY", "all_proxy", "HTTP_PROXY", "http_proxy", "HTTPS_PROXY", "https_proxy"):
    env.pop(k, None)

clips = []
cursor = 0.0
force = os.environ.get("FORCE", "") == "1"
for name, rate, pitch, gap, text, subs in SEGMENTS:
    path = os.path.join(VO_DIR, name + ".mp3")
    if force or not (os.path.isfile(path) and os.path.getsize(path) > 2048):
        cmd = [
            EDGE_TTS,
            "--voice", VOICE,
            "--rate=" + rate,
            "--pitch=" + pitch,
            "--text", text,
            "--write-media", path,
            "--no-progress",
        ]
        for attempt in range(6):
            try:
                subprocess.run(cmd, check=True, env=env, stderr=subprocess.DEVNULL)
                break
            except subprocess.CalledProcessError:
                if attempt == 5:
                    raise
                time.sleep(1.5 * (attempt + 1))
    d = duration(path)
    start = round(cursor + gap, 3)
    end = round(start + d, 3)
    cursor = end
    clips.append({
        "name": name,
        "voice": VOICE,
        "rate": rate,
        "pitch": pitch,
        "text": text,
        "subtitles": subs,
        "file": path,
        "gap_before": gap,
        "start": start,
        "duration": round(d, 3),
        "end": end,
    })
    print(f"{name:12s}  {start:6.3f}s -> {end:6.3f}s  ({d:5.3f}s)  {text}")

total_dur = round(cursor + 0.9, 1)
print(f"\nSpeech ends: {cursor:.3f}s | Target DUR: {total_dur:.1f}s")
sched = {"voice": VOICE, "clips": clips, "total_dur": total_dur}
out_json = os.path.join(VO_DIR, "schedule.json")
with open(out_json, "w") as f:
    json.dump(sched, f, indent=2, ensure_ascii=False)
print("Wrote", out_json)

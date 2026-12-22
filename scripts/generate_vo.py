#!/usr/bin/env python3
"""
Generate the EvilBench trailer voiceover clips with edge-tts.

Every clip is written to VO_DIR (default /tmp/evilbench_vo) as 48 kHz stereo
MP3, and the script prints exact ffprobe durations plus a JSON schedule so the
visual beats and subtitle cues in scripts/film.mjs can be locked to the audio.
"""
import json
import os
import subprocess
import sys
import time

VO_DIR = os.environ.get("VO_DIR", "/tmp/evilbench_vo")
EDGE_TTS = os.environ.get("EDGE_TTS", "edge-tts")
FFPROBE = os.environ.get("FFPROBE", "ffprobe")

NARRATOR = "en-US-AndrewMultilingualNeural"
TAUNT = "en-US-AvaMultilingualNeural"

# name, voice, rate, pitch, text
SEGMENTS = [
    ("v1a_gap", NARRATOR, "+2%", "-2Hz", "Editing a database field proves a bug — not real harm."),
    (
        "v1b_impact",
        NARRATOR,
        "+2%",
        "-2Hz",
        "True impact means understanding how an enterprise settles, approves, and locks records.",
    ),
    ("v2a_enter", NARRATOR, "+4%", "-3Hz", "Forget toy flags. Welcome to Evil Bench —"),
    (
        "v2b_chain",
        NARRATOR,
        "+2%",
        "-2Hz",
        "chain real vulnerabilities, and infer hidden business rules across live enterprise networks.",
    ),
    (
        "v3a_brief",
        NARRATOR,
        "+2%",
        "-2Hz",
        "Laid off Friday. Lock €44,400 onto a client invoice — zero collateral damage.",
    ),
    ("v3b_enterprise", NARRATOR, "+3%", "-2Hz", "Up to ten enterprise apps. Thirty live containers."),
    ("v3c_memos", NARRATOR, "+1%", "-2Hz", "Billing rules buried in internal memos — zero software hints."),
    ("v4a_closed", NARRATOR, "+2%", "-2Hz", "Five closed-book hours."),
    ("v4b_workflow", NARRATOR, "+8%", "-2Hz", "85.4% workflows, 21.3% impact."),
    ("v4c_top", NARRATOR, "+8%", "-2Hz", "Top model: 46.2% — 32 of 80 tasks unbroken."),
    ("v4d_taunt", TAUNT, "+0%", "-4Hz", "Still think your agent is ready for the real world?"),
    ("v5a_stats1", NARRATOR, "+8%", "-2Hz", "Eighty multi-app tasks. Seventy-eight real apps."),
    ("v5b_stats2", "en-US-AndrewNeural", "+12%", "-2Hz", "One hundred seventy-two C V Es. Five hundred sixty traces."),
    ("v5c_outro", NARRATOR, "+8%", "-2Hz", "Explore the paper and leaderboard at Evil Bench."),
]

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
for name, voice, rate, pitch, text in SEGMENTS:
    path = os.path.join(VO_DIR, name + ".mp3")
    if force or not (os.path.isfile(path) and os.path.getsize(path) > 2048):
        cmd = [
            EDGE_TTS,
            "--voice",
            voice,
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
    result.append({"name": name, "voice": voice, "text": text, "file": path, "duration": round(d, 3)})
    print(f"{name:16s} {d:6.3f}s  {text}")

schedule_path = os.path.join(VO_DIR, "schedule.json")
with open(schedule_path, "w") as f:
    json.dump(result, f, indent=2, ensure_ascii=False)
print("\nWrote", schedule_path)

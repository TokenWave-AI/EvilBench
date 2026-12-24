#!/usr/bin/env python3
"""
Procedural Dark Electro-Jazz & Bass Soundtrack + Pure-English Neural Voiceover
Sidechain Mixer for the ~24s EvilBench X (Twitter) Launch Cut.

Reads /tmp/evilbench_vo_x/schedule.json dynamically, mixes a punchy 124 BPM
dark groove synced to the 5 scene cuts, ducks cleanly under voiceover, and
masters to -14 LUFS / -1.2 dBTP (EBU R128).
"""
import json
import math
import os
import subprocess
import wave
import numpy as np

SR = 48000
VO_DIR = os.environ.get("VO_DIR", "/tmp/evilbench_vo_x")
FFMPEG_BIN = os.environ.get("FFMPEG", "ffmpeg")
SCHED = json.load(open(os.path.join(VO_DIR, "schedule.json")))
DUR = float(os.environ.get("DUR", str(SCHED["total_dur"])))
N = int(round(SR * DUR))
rng = np.random.default_rng(20261223)

L = np.zeros(N, dtype=np.float64)
R = np.zeros(N, dtype=np.float64)


def add_stereo(start_s, sig_l, sig_r=None, gain=1.0):
    if sig_r is None:
        sig_r = sig_l
    i0 = int(round(start_s * SR))
    if i0 >= N:
        return
    if i0 < 0:
        sig_l = sig_l[-i0:]
        sig_r = sig_r[-i0:]
        i0 = 0
    i1 = min(N, i0 + len(sig_l))
    ln = i1 - i0
    if ln <= 0:
        return
    L[i0:i1] += sig_l[:ln] * gain
    R[i0:i1] += sig_r[:ln] * gain


def midi_hz(m):
    return 440.0 * (2.0 ** ((m - 69) / 12.0))


def soft_clip(x, drive=1.5):
    return np.tanh(x * drive) / np.tanh(drive)


def fft_filter(x, cutoff, highpass=False, order=2):
    n = len(x)
    if n < 8:
        return x
    spec = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1.0 / SR)
    mag = 1.0 / np.sqrt(1.0 + (f / max(cutoff, 1.0)) ** (2 * order))
    if highpass:
        mag = 1.0 - mag
    return np.fft.irfft(spec * mag, n=n)


def synth_kick(dur=0.32, f0=148.0, f1=40.0, punch=1.0):
    tt = np.arange(int(dur * SR)) / SR
    freq = f1 + (f0 - f1) * np.exp(-tt * 28.0)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    env = np.exp(-tt * 9.5) * np.minimum(1.0, tt / 0.0025)
    click = np.exp(-tt * 160.0) * rng.normal(0, 0.22, len(tt))
    body = np.sin(phase) * env + 0.25 * np.sin(2 * phase) * env * np.exp(-tt * 12)
    return soft_clip(body + click * 0.45, 1.85) * punch


def synth_snare(dur=0.20):
    tt = np.arange(int(dur * SR)) / SR
    hp = fft_filter(rng.normal(0, 1.0, len(tt)), 1200.0, highpass=True, order=2)
    tone = np.sin(2 * np.pi * 195.0 * tt) * np.exp(-tt * 24.0)
    env = np.exp(-tt * 19.0) * np.minimum(1.0, tt / 0.0015)
    return soft_clip(hp * env * 0.58 + tone * 0.52, 1.4)


def synth_hat(dur=0.065, open_hat=False):
    tt = np.arange(int(dur * SR)) / SR
    hp = fft_filter(rng.normal(0, 1.0, len(tt)), 6500.0, highpass=True, order=2)
    decay = 18.0 if open_hat else 68.0
    env = np.exp(-tt * decay) * np.minimum(1.0, tt / 0.001)
    return hp * env * 0.12


def synth_bass(midi, dur, grit=1.75):
    tt = np.arange(int(dur * SR)) / SR
    f = midi_hz(midi)
    saw = 2.0 * ((tt * f) % 1.0) - 1.0
    sub = np.sin(2 * np.pi * f * tt)
    lp = fft_filter(0.48 * saw + 0.74 * sub, 1100.0, order=2)
    env = np.minimum(1.0, tt / 0.007) * np.exp(-tt * 3.4)
    return soft_clip(lp * env, grit)


def synth_brass(midis, dur=0.45):
    tt = np.arange(int(dur * SR)) / SR
    sl = np.zeros_like(tt)
    sr_ = np.zeros_like(tt)
    for k, m in enumerate(midis):
        f = midi_hz(m)
        s1 = 2.0 * ((tt * f * 0.997) % 1.0) - 1.0
        s2 = 2.0 * ((tt * f * 1.003) % 1.0) - 1.0
        pan = (k / max(1, len(midis) - 1)) * 0.6 + 0.2
        sl += (s1 * 0.6 + s2 * 0.4) * (1.0 - pan * 0.4)
        sr_ += (s1 * 0.4 + s2 * 0.6) * (0.6 + pan * 0.4)
    env = np.minimum(1.0, tt / 0.016) * np.exp(-tt * 4.5)
    sl = soft_clip(fft_filter(sl * env / len(midis), 2400.0, order=3), 1.45)
    sr_ = soft_clip(fft_filter(sr_ * env / len(midis), 2400.0, order=3), 1.45)
    return sl, sr_


def synth_sub_hit(dur=1.4, f0=96.0, f1=32.0):
    tt = np.arange(int(dur * SR)) / SR
    freq = f1 + (f0 - f1) * np.exp(-tt * 4.6)
    ph = 2 * np.pi * np.cumsum(freq) / SR
    env = np.minimum(1.0, tt / 0.008) * np.exp(-tt * 2.5)
    return soft_clip(np.sin(ph) * env * 1.1, 1.7)


# Warm dark D-minor pad bed throughout the 24s cut.
t_all = np.arange(N) / SR
pad_l = np.zeros(N)
pad_r = np.zeros(N)
for m, p in [(38, 0.5), (50, 0.35), (57, 0.65), (62, 0.4), (65, 0.6)]:
    f = midi_hz(m)
    w = np.sin(2 * np.pi * f * t_all) + 0.25 * np.sin(2 * np.pi * f * 2.002 * t_all)
    pad_l += w * (1.0 - p * 0.4)
    pad_r += w * (0.6 + p * 0.4)
pad_env = np.minimum(1.0, t_all / 0.6) * np.minimum(1.0, np.maximum(0.0, (DUR - t_all) / 1.4))
L += pad_l * pad_env * 0.055
R += pad_r * pad_env * 0.055

# Driving 124 BPM dark electro-jazz groove from the Case drop (~3.0s) through 22.8s,
# with a tense cinematic sub/pad pulse during the 3s cold-open hook!
BPM = 124.0
BEAT = 60.0 / BPM
STEP = BEAT / 2.0  # 8th notes
bass_line = [38, 38, 41, 38, 45, 43, 41, 36]
case_start = float(SCHED["clips"][1]["start"]) - 0.12 if len(SCHED["clips"]) > 1 else 3.0
outro_start = float(SCHED["clips"][-1]["start"]) - 0.12
step_idx = 0
t_cur = 0.0
while t_cur < DUR - 2.0:
    b_in_bar = step_idx % 8
    in_hook = t_cur < case_start - 0.05
    drive = 0.45 if in_hook else (1.02 if t_cur < outro_start else 0.72)
    if in_hook:
        if b_in_bar in (0, 4):
            add_stereo(t_cur, synth_kick(punch=0.65), gain=0.34)
        add_stereo(t_cur, synth_hat(open_hat=False), gain=0.25)
    else:
        if b_in_bar in (0, 3, 6):
            add_stereo(t_cur, synth_kick(punch=0.84 * drive), gain=0.42)
        if b_in_bar in (2, 6):
            add_stereo(t_cur, synth_snare(), gain=0.22 * drive)
        add_stereo(t_cur, synth_hat(open_hat=(b_in_bar == 7)), gain=0.45 * drive)
        if b_in_bar in (0, 2, 4, 5, 7):
            add_stereo(t_cur, synth_bass(bass_line[b_in_bar], STEP * 1.45), gain=0.34 * drive)
        if b_in_bar == 0 and (step_idx // 8) % 2 == 0:
            bl, br = synth_brass([50, 57, 60, 64], 0.55)
            add_stereo(t_cur, bl, br, gain=0.26 * drive)
    step_idx += 1
    t_cur = step_idx * STEP

# Dynamic accent hits synced precisely to every scene cut in schedule.json!
add_stereo(0.02, synth_sub_hit(dur=1.6, f0=108.0, f1=34.0), gain=0.62)
for idx, cl in enumerate(SCHED["clips"][1:], start=1):
    cut_t = max(0.05, float(cl["start"]) - 0.11)
    g = 0.65 if idx == len(SCHED["clips"]) - 1 else (0.56 if idx == 1 else 0.44)
    add_stereo(cut_t, synth_sub_hit(), gain=g)
bl, br = synth_brass([50, 57, 62, 65, 69], 1.8)
add_stereo(outro_start, bl, br, gain=0.48)

# Load voiceover clips from schedule.json & verify zero overlaps.
VO = np.zeros(N, dtype=np.float64)
duck_mask = np.zeros(N, dtype=np.float64)


def load_mp3_mono_48k(path):
    cmd = [FFMPEG_BIN, "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    raw = subprocess.check_output(cmd)
    arr = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    arr = fft_filter(arr, 75.0, highpass=True, order=2)
    pk = np.max(np.abs(arr))
    if pk > 1e-5:
        arr = arr / pk * 0.88
    return arr


prev_end = None
for clip in SCHED["clips"]:
    st = float(clip["start"])
    en = float(clip["end"])
    if prev_end is not None:
        assert st - prev_end >= 0.15, f"VO overlap before {clip['name']}: gap {st - prev_end:.3f}s"
    prev_end = en
    sig = load_mp3_mono_48k(clip["file"]) * 1.22
    i0 = int(round(st * SR))
    i1 = min(N, i0 + len(sig))
    ln = i1 - i0
    if ln > 0:
        VO[i0:i1] += sig[:ln]
        pad_s = int(0.14 * SR)
        duck_mask[max(0, i0 - pad_s) : min(N, i1 + pad_s)] = 1.0

assert prev_end is not None and prev_end <= DUR - 0.5, f"VO end {prev_end} too close to DUR {DUR}"
print(f"X-cut VO verified: {len(SCHED['clips'])} clips, zero overlaps, last VO ends {prev_end:.3f}s / {DUR:.1f}s")

# Smooth asymmetric ducking envelope.
env_sr = 500
hop = SR // env_sr
n_env = N // hop + 1
mask_ds = np.array([duck_mask[k * hop : (k + 1) * hop].max() if k * hop < N else 0.0 for k in range(n_env)])
sm = np.zeros(n_env)
att = math.exp(-1.0 / (0.025 * env_sr))
rel = math.exp(-1.0 / (0.24 * env_sr))
prev = 0.0
for k in range(n_env):
    c_ = att if mask_ds[k] > prev else rel
    prev = mask_ds[k] + (prev - mask_ds[k]) * c_
    sm[k] = prev
duck_smooth = np.interp(np.arange(N), np.arange(n_env) * hop, sm)
music_gain = 0.60 * (1.0 - 0.72 * duck_smooth)

mix_l = L * music_gain + VO
mix_r = R * music_gain + VO

tail = int(0.75 * SR)
mix_l[-tail:] *= np.linspace(1.0, 0.0, tail)
mix_r[-tail:] *= np.linspace(1.0, 0.0, tail)

peak = max(np.max(np.abs(mix_l)), np.max(np.abs(mix_r)), 1e-6)
mix_l = soft_clip(mix_l / peak * 0.92, 1.12)
mix_r = soft_clip(mix_r / peak * 0.92, 1.12)

raw_path = os.environ.get("RAW_WAV", "/tmp/evilbench_x_raw.wav")
out_path = os.environ.get("OUT_WAV", "/tmp/evilbench_x_soundtrack.wav")
interleaved = np.empty((N * 2,), dtype=np.int16)
interleaved[0::2] = np.clip(mix_l * 32767.0, -32768, 32767).astype(np.int16)
interleaved[1::2] = np.clip(mix_r * 32767.0, -32768, 32767).astype(np.int16)

with wave.open(raw_path, "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    wf.writeframes(interleaved.tobytes())

loudnorm = "loudnorm=I=-14:TP=-1.2:LRA=11"
probe = subprocess.run(
    [FFMPEG_BIN, "-hide_banner", "-nostats", "-y", "-i", raw_path, "-af", loudnorm + ":print_format=json", "-f", "null", "-"],
    check=True,
    capture_output=True,
    text=True,
)
txt = probe.stderr
stats = json.loads(txt[txt.rfind("{") : txt.rfind("}") + 1])
loudnorm2 = (
    loudnorm
    + f":measured_I={stats['input_i']}:measured_TP={stats['input_tp']}"
    + f":measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}"
    + f":offset={stats['target_offset']}:linear=true:print_format=summary"
)
subprocess.run(
    [FFMPEG_BIN, "-v", "error", "-y", "-i", raw_path, "-af", loudnorm2, "-ar", str(SR), "-c:a", "pcm_s16le", out_path],
    check=True,
)
print(f"Wrote {out_path} ({DUR:.1f}s, {os.path.getsize(out_path)/1024/1024:.2f} MB)")

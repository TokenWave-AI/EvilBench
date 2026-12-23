#!/usr/bin/env python3
"""
Procedural Dark Electro-Jazz & Volcanic Bass Soundtrack
+ Pure-English Neural Voiceover Sidechain Mixer for the 107.5s EvilBench Research Film.

Run scripts/generate_vo.py first to populate /tmp/evilbench_vo/*.mp3, then run
this script. The final master is loudness-normalized to -14 LUFS (EBU R128).
"""
import json
import math
import os
import subprocess
import wave
import numpy as np

SR = 48000
DUR = 107.5
N = int(SR * DUR)
rng = np.random.default_rng(20261215)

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
    """Zero-phase Butterworth-shaped magnitude filter via FFT (clean, no ringing tail)."""
    n = len(x)
    if n < 8:
        return x
    spec = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1.0 / SR)
    mag = 1.0 / np.sqrt(1.0 + (f / max(cutoff, 1.0)) ** (2 * order))
    if highpass:
        mag = 1.0 - mag
    return np.fft.irfft(spec * mag, n=n)


def synth_kick(dur=0.35, f0=145.0, f1=38.0, punch=1.0):
    tt = np.arange(int(dur * SR)) / SR
    freq = f1 + (f0 - f1) * np.exp(-tt * 28.0)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    env = np.exp(-tt * 9.5) * np.minimum(1.0, tt / 0.0025)
    click = np.exp(-tt * 160.0) * rng.normal(0, 0.22, len(tt))
    body = np.sin(phase) * env + 0.25 * np.sin(2 * phase) * env * np.exp(-tt * 12)
    return soft_clip(body + click * 0.45, 1.9) * punch


def synth_snare(dur=0.22):
    tt = np.arange(int(dur * SR)) / SR
    noise = rng.normal(0, 1.0, len(tt))
    hp = fft_filter(noise, 1200.0, highpass=True, order=2)
    tone = np.sin(2 * np.pi * 195.0 * tt) * np.exp(-tt * 24.0)
    env = np.exp(-tt * 19.0) * np.minimum(1.0, tt / 0.0015)
    return soft_clip(hp * env * 0.62 + tone * 0.55, 1.4)


def synth_hat(dur=0.07, open_hat=False):
    tt = np.arange(int(dur * SR)) / SR
    noise = rng.normal(0, 1.0, len(tt))
    hp = fft_filter(noise, 6500.0, highpass=True, order=2)
    decay = 17.0 if open_hat else 68.0
    env = np.exp(-tt * decay) * np.minimum(1.0, tt / 0.001)
    return hp * env * 0.13


def synth_bass(midi, dur, grit=1.8):
    tt = np.arange(int(dur * SR)) / SR
    f = midi_hz(midi)
    saw = 2.0 * ((tt * f) % 1.0) - 1.0
    sub = np.sin(2 * np.pi * f * tt)
    raw = 0.5 * saw + 0.72 * sub
    # Clean zero-phase low-pass removes harsh aliasing from the saw harmonics.
    lp = fft_filter(raw, 1150.0, order=2)
    env = np.minimum(1.0, tt / 0.007) * np.exp(-tt * 3.4)
    return soft_clip(lp * env, grit)


def synth_brass_stab(midis, dur=0.38):
    tt = np.arange(int(dur * SR)) / SR
    sig_l = np.zeros_like(tt)
    sig_r = np.zeros_like(tt)
    for k, m in enumerate(midis):
        f = midi_hz(m)
        s1 = 2.0 * ((tt * f * 0.997) % 1.0) - 1.0
        s2 = 2.0 * ((tt * f * 1.003) % 1.0) - 1.0
        pan = (k / max(1, len(midis) - 1)) * 0.6 + 0.2
        sig_l += (s1 * 0.6 + s2 * 0.4) * (1.0 - pan * 0.4)
        sig_r += (s1 * 0.4 + s2 * 0.6) * (0.6 + pan * 0.4)
    env = np.minimum(1.0, tt / 0.016) * np.exp(-tt * 5.0)
    # Warm brass: steep low-pass at 2.6 kHz, gentle high shelf roll-off.
    sig_l = fft_filter(sig_l * env / len(midis), 2600.0, order=3)
    sig_r = fft_filter(sig_r * env / len(midis), 2600.0, order=3)
    sig_l = soft_clip(sig_l, 1.5)
    sig_r = soft_clip(sig_r, 1.5)
    return sig_l, sig_r


def synth_chime(midi, dur=0.45):
    tt = np.arange(int(dur * SR)) / SR
    f = midi_hz(midi)
    s = (
        np.sin(2 * np.pi * f * tt)
        + 0.42 * np.sin(2 * np.pi * f * 2.0 * tt) * np.exp(-tt * 8)
        + 0.18 * np.sin(2 * np.pi * f * 3.01 * tt) * np.exp(-tt * 14)
    )
    env = np.minimum(1.0, tt / 0.004) * np.exp(-tt * 6.5)
    return s * env


def synth_whoosh(dur=0.45, up=True):
    tt = np.arange(int(dur * SR)) / SR
    noise = rng.normal(0, 1.0, len(tt))
    env = np.sin(np.pi * tt / dur) ** 1.6
    f0, f1 = (180.0, 1400.0) if up else (1400.0, 180.0)
    freq = np.linspace(f0, f1, len(tt))
    carrier = np.sin(2 * np.pi * np.cumsum(freq) / SR)
    return (fft_filter(noise, 3200.0, order=2) * 0.42 + carrier * 0.32) * env


def synth_volcano_drop(dur=2.4):
    tt = np.arange(int(dur * SR)) / SR
    freq = 32.0 + 130.0 * np.exp(-tt * 5.5)
    sub = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-tt * 1.35)
    roar = rng.normal(0, 1.0, len(tt))
    roar_lp = fft_filter(roar, 320.0, order=2)
    roar_env = np.minimum(1.0, tt / 0.03) * np.exp(-tt * 1.15)
    crack = fft_filter(rng.normal(0, 1.0, len(tt)), 4500.0, order=2) * np.exp(-tt * 32.0) * 0.7
    return soft_clip(sub * 1.25 + roar_lp * roar_env * 1.25 + crack, 2.1)


def synth_sub_drop(dur=1.9, f0=92.0, f1=30.0, decay=2.6):
    tt = np.arange(int(dur * SR)) / SR
    freq = f1 + (f0 - f1) * np.exp(-tt * 4.2)
    ph = 2 * np.pi * np.cumsum(freq) / SR
    env = np.minimum(1.0, tt / 0.004) * np.exp(-tt * decay)
    return soft_clip((np.sin(ph) + 0.22 * np.sin(2 * ph)) * env, 1.8)


def synth_portcullis_slam(dur=1.6):
    tt = np.arange(int(dur * SR)) / SR
    thud = np.sin(2 * np.pi * (36 + 88 * np.exp(-tt * 14)) * tt) * np.exp(-tt * 4.8)
    metal = fft_filter(rng.normal(0, 1.0, len(tt)), 2600.0, highpass=True, order=2)
    metal *= np.exp(-tt * 9.0) * np.minimum(1.0, tt / 0.002)
    grate = np.sign(np.sin(2 * np.pi * 84.0 * tt)) * np.exp(-tt * 6.0) * 0.12
    return soft_clip(thud * 1.3 + metal * 0.5 + fft_filter(grate, 1800.0, order=2), 2.0)


def synth_glitch(dur=0.18, freq=520.0):
    tt = np.arange(int(dur * SR)) / SR
    sq = np.sign(np.sin(2 * np.pi * freq * tt))
    mod = np.sign(np.sin(2 * np.pi * 38.0 * tt))
    env = np.exp(-tt * 10.0)
    return fft_filter((sq * mod * 0.45 + rng.normal(0, 0.35, len(tt))) * env, 4200.0, order=2)


# ==============================================================================
# TIMELINE (locked to /tmp/evilbench_vo/schedule.json)
# ==============================================================================
T_ACT2 = 12.27
T_ACT3 = 19.05
T_ACT4 = 40.90
T_SLAM = 47.42
T_ACT5 = 51.62
T_BEAT52 = 58.94
T_BEAT53 = 66.83
T_ACT6 = 73.81
T_BEAT62 = 82.69
T_ACT7 = 90.85
T_FORTRESS = 91.80
T_BEAT7B = 100.14

# ==============================================================================
# ACT I (0.0 - 12.27s): Cool Clean Cyber Terminal Pulse + Riser (124 BPM)
# ==============================================================================
beat = 60.0 / 124.0
arp_notes = [64, 67, 71, 76, 74, 71, 67, 71]
step = beat / 2.0
ts = 0.0
idx = 0
while ts < T_ACT2 - 1.4:
    m = arp_notes[idx % len(arp_notes)]
    ch = synth_chime(m, 0.24)
    pan = 0.35 if idx % 2 == 0 else 0.65
    add_stereo(ts, ch * (1 - pan * 0.4), ch * (0.6 + pan * 0.4), gain=0.18)
    if idx % 2 == 0:
        add_stereo(ts, synth_kick(0.25, 115, 48, 0.50), gain=0.40)
    if idx % 4 == 2:
        add_stereo(ts, synth_hat(0.05), gain=0.35)
    ts += step
    idx += 1

# Achievement pings as the two dials resolve (check ≈ 7.4s, cross ≈ 8.5s)
for ct, cm in [(7.4, 79), (8.5, 83), (9.7, 88)]:
    c = synth_chime(cm, 0.35)
    add_stereo(ct, c, c, gain=0.28)

# Tension riser + glitch into Act II
riser_t = np.arange(int(1.4 * SR)) / SR
rfreq = 120.0 * (2.0 ** (riser_t * 2.2))
riser = np.sin(2 * np.pi * np.cumsum(rfreq) / SR) * (riser_t / 1.4) ** 1.5
rnoise = fft_filter(rng.normal(0, 0.35, len(riser_t)), 3000.0, order=2) * (riser_t / 1.4) ** 2.0
add_stereo(T_ACT2 - 1.47, soft_clip(riser * 0.5 + rnoise, 1.6), gain=0.65)
for gt in [T_ACT2 - 1.17, T_ACT2 - 0.82, T_ACT2 - 0.52, T_ACT2 - 0.27]:
    g = synth_glitch(0.12, 340 + (gt - (T_ACT2 - 1.27)) * 400)
    add_stereo(gt, g, g * 0.7, gain=0.46)

# ==============================================================================
# ACT II - VII (12.27 - 91.80s): VOLCANIC DROP + KAKEGURUI DARK ELECTRO-JAZZ
# ==============================================================================
vdrop = synth_volcano_drop(2.5)
add_stereo(T_ACT2, vdrop, vdrop * 0.96, gain=0.92)
add_stereo(T_ACT2, synth_sub_drop(2.0, 86, 30, 2.2), gain=0.55)

bass_pattern = [
    (0.0, 38, 0.42), (0.75, 38, 0.25), (1.0, 41, 0.35), (1.5, 44, 0.35),
    (2.0, 45, 0.42), (2.75, 46, 0.25), (3.0, 45, 0.32), (3.5, 43, 0.32),
    (4.0, 38, 0.42), (4.75, 41, 0.25), (5.0, 44, 0.35), (5.5, 45, 0.35),
    (6.0, 49, 0.40), (6.5, 50, 0.35), (7.0, 46, 0.32), (7.5, 45, 0.32),
]
stab_chords = [
    (0.0, [50, 53, 57, 62, 64]),
    (1.5, [57, 61, 64, 67, 70]),
    (3.0, [58, 62, 65, 69]),
    (4.5, [50, 53, 57, 61]),
    (6.0, [57, 61, 64, 67, 70]),
    (7.25, [50, 53, 57, 62]),
]

bar_len = 8.0 * beat
cur = T_ACT2
while cur < T_FORTRESS:
    # Slightly leaner drums under the empirical-results beats; fuller elsewhere.
    sec = 0.86 if T_ACT5 <= cur < T_ACT7 else 1.0
    for b in range(8):
        bt = cur + b * beat
        if bt >= T_FORTRESS:
            break
        if b in (0, 2, 4, 6) or (b == 5 and cur >= T_SLAM):
            add_stereo(bt, synth_kick(0.32, 150, 39, 1.0), gain=0.68 * sec)
        if b in (1, 3, 5, 7):
            add_stereo(bt, synth_snare(0.20), gain=0.52 * sec)
        add_stereo(bt, synth_hat(0.055, False), gain=0.38 * sec)
        add_stereo(bt + beat * 0.62, synth_hat(0.085, b % 2 == 1), gain=0.34 * sec)

    for off, m, d in bass_pattern:
        bt = cur + off * beat
        if bt < T_FORTRESS:
            bs = synth_bass(m, d, grit=1.9)
            add_stereo(bt, bs, bs * 0.98, gain=0.48)

    stab_gain = 0.28 if cur < T_ACT5 else 0.22
    for off, chord in stab_chords:
        bt = cur + off * beat
        if bt < T_FORTRESS:
            sl, sr = synth_brass_stab(chord, 0.34)
            add_stereo(bt, sl, sr, gain=stab_gain)
    cur += bar_len

# Scene-cut whooshes (kept subtle so the narration stays forward)
for ct in [T_ACT3, T_ACT4, T_ACT5, T_BEAT52, T_BEAT53, T_ACT6, T_BEAT62, T_ACT7, T_FORTRESS, T_BEAT7B]:
    w = synth_whoosh(0.30, up=True)
    add_stereo(ct - 0.14, w, w * 0.85, gain=0.27)

# Act III: the €2,226.40 ledger balances into place with a muted coin chime
coin = synth_chime(93, 0.28) * 0.55 + synth_chime(98, 0.28) * 0.45
add_stereo(27.45, coin * 0.7, coin, gain=0.26)

# Beat-change glitches (findings & takeaways)
for idx_g, gt in enumerate([T_BEAT52 - 0.04, T_BEAT53 - 0.04, T_BEAT62 - 0.04, T_ACT7 - 0.04]):
    g = synth_glitch(0.16, 460 + idx_g * 75)
    add_stereo(gt, g, g * 0.8, gain=0.30)

# Scene-cut sub-drops + the portcullis slam (locked to the exact visual impact)
add_stereo(T_ACT3, synth_sub_drop(1.6, 84, 32, 3.0), gain=0.50)
add_stereo(T_ACT4, synth_sub_drop(1.7, 88, 31, 2.8), gain=0.55)
add_stereo(T_ACT7, synth_sub_drop(1.4, 96, 34, 3.4), gain=0.48)
w7 = synth_whoosh(0.26, up=False)
add_stereo(T_ACT7 - 0.13, w7, w7 * 0.85, gain=0.32)
add_stereo(T_SLAM, synth_portcullis_slam(1.7), gain=0.80)

# ==============================================================================
# ACT VII FINALE (91.80 - 107.5s): GRAND DARK-CRIMSON CHORD & VOLCANIC OUTRO
# ==============================================================================
add_stereo(T_FORTRESS, synth_volcano_drop(2.3), gain=0.78)
add_stereo(T_FORTRESS, synth_sub_drop(2.0, 90, 30, 2.2), gain=0.50)
pad_dur = DUR - T_FORTRESS
tt_pad = np.arange(int(pad_dur * SR)) / SR
pad_l = np.zeros_like(tt_pad)
pad_r = np.zeros_like(tt_pad)
for k, m in enumerate([38, 45, 50, 53, 57, 62, 64]):
    f = midi_hz(m)
    vib = 1.0 + 0.002 * np.sin(2 * np.pi * 4.5 * tt_pad + k)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    tone = 0.65 * np.sin(ph) + 0.35 * np.sin(2 * ph)
    pad_l += tone * (0.85 if k % 2 == 0 else 0.55)
    pad_r += tone * (0.55 if k % 2 == 0 else 0.85)
pad_env = np.minimum(1.0, tt_pad / 0.6) * np.exp(-np.maximum(0.0, tt_pad - 8.0) * 0.42)
fade_out = np.clip((pad_dur - tt_pad) / 2.2, 0.0, 1.0)
add_stereo(T_FORTRESS, pad_l * pad_env * fade_out / 5.5, pad_r * pad_env * fade_out / 5.5, gain=0.58)

# ==============================================================================
# MASTER MUSIC BED: sub-clean high-pass, warm saturation, gentle headroom
# ==============================================================================
for ch in (L, R):
    ch[:] = fft_filter(ch, 28.0, highpass=True, order=2)
peak_m = max(np.max(np.abs(L)), np.max(np.abs(R)), 1e-6)
L = soft_clip(L / peak_m * 0.85, 1.2)
R = soft_clip(R / peak_m * 0.85, 1.2)

# ==============================================================================
# MIX DUAL-VOICE NEURAL VOICEOVER WITH SMOOTH SIDECHAIN DUCKING
# ==============================================================================
VO_DIR = os.environ.get("VO_DIR", "/tmp/evilbench_vo")
FFMPEG_BIN = os.environ.get("FFMPEG", "ffmpeg")

# Start times are locked to the generated clip durations (see generate_vo.py).
vo_schedule = [
    (0.450, "v1a_gap.mp3", 1.16),
    (7.690, "v1b_impact.mp3", 1.18),
    (13.116, "v2a_bench.mp3", 1.20),
    (19.550, "v3a_brief.mp3", 1.20),
    (26.070, "v3b_rules.mp3", 1.18),
    (33.334, "v3c_fail.mp3", 1.18),
    (41.400, "v4a_scale.mp3", 1.18),
    (47.466, "v4b_closed.mp3", 1.18),
    (52.124, "v5a_rules.mp3", 1.20),
    (59.222, "v5b_workflow.mp3", 1.20),
    (67.112, "v5c_leader.mp3", 1.20),
    (74.314, "v6a_surge.mp3", 1.20),
    (82.972, "v6b_defense.mp3", 1.20),
    (91.902, "v7a_stats.mp3", 1.18),
    (100.442, "v7b_outro.mp3", 1.18),
]

FFPROBE = os.environ.get("FFPROBE", "ffprobe")


def _vo_dur(path):
    out = subprocess.check_output(
        [FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path]
    )
    return float(out.decode().strip())


_prev_end = None
for _st, _name, _g in vo_schedule:
    _p = os.path.join(VO_DIR, _name)
    if os.path.isfile(_p):
        if _prev_end is not None:
            assert _st - _prev_end >= 0.35, f"VO overlap before {_name}: gap {_st - _prev_end:.3f}s"
        _prev_end = _st + _vo_dur(_p)
assert _prev_end is not None and _prev_end <= DUR - 0.3, "VO exceeds film duration"
print(f"VO placement verified: {len(vo_schedule)} clips, zero overlaps, last VO ends {_prev_end:.3f}s")

VO = np.zeros(N, dtype=np.float64)
duck_mask = np.zeros(N, dtype=np.float64)


def load_mp3_mono_48k(path):
    cmd = [FFMPEG_BIN, "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    raw = subprocess.check_output(cmd)
    arr = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    arr = fft_filter(arr, 75.0, highpass=True, order=2)
    pk = np.max(np.abs(arr))
    if pk > 1e-5:
        arr = arr / pk * 0.86
    return arr


for start_s, name, gain in vo_schedule:
    path = os.path.join(VO_DIR, name)
    if not os.path.isfile(path):
        print(f"WARN missing VO: {path}")
        continue
    sig = load_mp3_mono_48k(path) * gain
    i0 = int(round(start_s * SR))
    i1 = min(N, i0 + len(sig))
    ln = i1 - i0
    if ln > 0:
        VO[i0:i1] += sig[:ln]
        pad_s = int(0.18 * SR)
        d0 = max(0, i0 - pad_s)
        d1 = min(N, i1 + pad_s)
        duck_mask[d0:d1] = 1.0

# Smooth asymmetric ducking envelope computed at 500 Hz then interpolated.
env_sr = 500
hop = SR // env_sr
n_env = N // hop + 1
mask_ds = np.zeros(n_env)
for k in range(n_env):
    seg = duck_mask[k * hop : (k + 1) * hop]
    if len(seg):
        mask_ds[k] = seg.max()
sm = np.zeros(n_env)
# fast attack (0.03 s), slow release (0.28 s)
att = math.exp(-1.0 / (0.03 * env_sr))
rel = math.exp(-1.0 / (0.28 * env_sr))
prev = 0.0
for k in range(n_env):
    c = att if mask_ds[k] > prev else rel
    prev = mask_ds[k] + (prev - mask_ds[k]) * c
    sm[k] = prev
duck_smooth = np.interp(np.arange(N), np.arange(n_env) * hop, sm)
# Music ducks to ~26% under speech; returns smoothly between lines.
music_gain = 0.62 * (1.0 - 0.74 * duck_smooth)

mix_l = L * music_gain + VO
mix_r = R * music_gain + VO

# Global 0.9s tail fade
tail = int(0.9 * SR)
mix_l[-tail:] *= np.linspace(1.0, 0.0, tail)
mix_r[-tail:] *= np.linspace(1.0, 0.0, tail)

# Gentle pre-limiter headroom (final loudness normalization happens in ffmpeg).
peak = max(np.max(np.abs(mix_l)), np.max(np.abs(mix_r)), 1e-6)
mix_l = soft_clip(mix_l / peak * 0.92, 1.12)
mix_r = soft_clip(mix_r / peak * 0.92, 1.12)

raw_path = os.environ.get("RAW_WAV", "/tmp/evilbench_soundtrack_vo_raw.wav")
out_path = os.environ.get("OUT_WAV", "/tmp/evilbench_soundtrack_vo.wav")
interleaved = np.empty((N * 2,), dtype=np.int16)
interleaved[0::2] = np.clip(mix_l * 32767.0, -32768, 32767).astype(np.int16)
interleaved[1::2] = np.clip(mix_r * 32767.0, -32768, 32767).astype(np.int16)

with wave.open(raw_path, "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    wf.writeframes(interleaved.tobytes())

# Broadcast loudness normalization: two-pass EBU R128 to -14 LUFS, -1.2 dBTP.
loudnorm = os.environ.get("LOUDNORM", "loudnorm=I=-14:TP=-1.2:LRA=11")
# Pass 1: measure the raw mix (loudnorm prints its JSON block to stderr).
probe = subprocess.run(
    [FFMPEG_BIN, "-hide_banner", "-nostats", "-y", "-i", raw_path, "-af", loudnorm + ":print_format=json", "-f", "null", "-"],
    check=True,
    capture_output=True,
    text=True,
)
txt = probe.stderr
stats = json.loads(txt[txt.rfind("{") : txt.rfind("}") + 1])
# Pass 2: linear normalization using the measured programme values.
loudnorm2 = (
    loudnorm
    + f":measured_I={stats['input_i']}:measured_TP={stats['input_tp']}"
    + f":measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}"
    + f":offset={stats['target_offset']}:linear=true:print_format=summary"
)
subprocess.run(
    [
        FFMPEG_BIN,
        "-v",
        "error",
        "-y",
        "-i",
        raw_path,
        "-af",
        loudnorm2,
        "-ar",
        str(SR),
        "-c:a",
        "pcm_s16le",
        out_path,
    ],
    check=True,
)
print(f"Wrote {out_path} ({DUR:.1f}s, {os.path.getsize(out_path)/1024/1024:.2f} MB)")

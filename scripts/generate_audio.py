#!/usr/bin/env python3
"""
Procedural Kakegurui-inspired Dark Electro-Jazz & Volcanic Bass Soundtrack
+ Dual-Voice Neural Voiceover Sidechain Mixer for the 69s EvilBench Trailer.
"""
import math
import os
import subprocess
import wave
import numpy as np

SR = 48000
DUR = 69.0
N = int(SR * DUR)
rng = np.random.default_rng(20261215)

L = np.zeros(N, dtype=np.float64)
R = np.zeros(N, dtype=np.float64)


def add_stereo(start_s, sig_l, sig_r=None, gain=1.0):
    if sig_r is None:
        sig_r = sig_l
    i0 = int(start_s * SR)
    if i0 >= N:
        return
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


def synth_kick(dur=0.35, f0=145.0, f1=38.0, punch=1.0):
    tt = np.arange(int(dur * SR)) / SR
    freq = f1 + (f0 - f1) * np.exp(-tt * 28.0)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    env = np.exp(-tt * 9.5) * np.minimum(1.0, tt / 0.003)
    click = np.exp(-tt * 140.0) * rng.normal(0, 0.25, len(tt))
    return soft_clip(np.sin(phase) * env + click * 0.4, 1.8) * punch


def synth_snare(dur=0.22):
    tt = np.arange(int(dur * SR)) / SR
    noise = rng.normal(0, 1.0, len(tt))
    hp = np.diff(noise, prepend=0.0)
    tone = np.sin(2 * np.pi * 195.0 * tt) * np.exp(-tt * 24.0)
    env = np.exp(-tt * 18.0) * np.minimum(1.0, tt / 0.002)
    return soft_clip(hp * env * 0.65 + tone * 0.55, 1.4)


def synth_hat(dur=0.07, open_hat=False):
    tt = np.arange(int(dur * SR)) / SR
    noise = rng.normal(0, 1.0, len(tt))
    hp = np.diff(np.diff(noise, prepend=0.0), prepend=0.0)
    decay = 16.0 if open_hat else 65.0
    env = np.exp(-tt * decay) * np.minimum(1.0, tt / 0.001)
    return hp * env * 0.14


def synth_bass(midi, dur, grit=1.8):
    tt = np.arange(int(dur * SR)) / SR
    f = midi_hz(midi)
    saw = 2.0 * ((tt * f) % 1.0) - 1.0
    sub = np.sin(2 * np.pi * f * tt)
    raw = 0.55 * saw + 0.65 * sub
    env = np.minimum(1.0, tt / 0.008) * np.exp(-tt * 3.8)
    # Vectorized smoothing approximation for speed
    kernel = np.exp(-np.arange(18) / 5.0)
    kernel /= kernel.sum()
    lp = np.convolve(raw, kernel, mode="same")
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
    env = np.minimum(1.0, tt / 0.018) * np.exp(-tt * 5.2)
    sig_l = soft_clip(sig_l * env / len(midis), 1.6)
    sig_r = soft_clip(sig_r * env / len(midis), 1.6)
    return sig_l, sig_r


def synth_chime(midi, dur=0.45):
    tt = np.arange(int(dur * SR)) / SR
    f = midi_hz(midi)
    s = (
        np.sin(2 * np.pi * f * tt)
        + 0.45 * np.sin(2 * np.pi * f * 2.0 * tt) * np.exp(-tt * 8)
        + 0.22 * np.sin(2 * np.pi * f * 3.01 * tt) * np.exp(-tt * 14)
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
    return (noise * 0.4 + carrier * 0.35) * env


def synth_volcano_drop(dur=2.4):
    tt = np.arange(int(dur * SR)) / SR
    freq = 34.0 + 130.0 * np.exp(-tt * 5.5)
    sub = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-tt * 1.35)
    roar = rng.normal(0, 1.0, len(tt))
    kernel = np.ones(48) / 48.0
    roar_lp = np.convolve(roar, kernel, mode="same")
    roar_env = np.minimum(1.0, tt / 0.03) * np.exp(-tt * 1.1)
    crack = rng.normal(0, 1.0, len(tt)) * np.exp(-tt * 32.0) * 0.8
    return soft_clip(sub * 1.2 + roar_lp * roar_env * 1.3 + crack, 2.2)


def synth_glitch(dur=0.18, freq=520.0):
    tt = np.arange(int(dur * SR)) / SR
    sq = np.sign(np.sin(2 * np.pi * freq * tt))
    mod = np.sign(np.sin(2 * np.pi * 38.0 * tt))
    env = np.exp(-tt * 10.0)
    return (sq * mod * 0.5 + rng.normal(0, 0.35, len(tt))) * env


# ==============================================================================
# ACT I (0.0 - 12.2s): Cool Clean Cyber Terminal Pulse + Riser (124 BPM)
# ==============================================================================
beat = 60.0 / 124.0
arp_notes = [64, 67, 71, 76, 74, 71, 67, 71]
step = beat / 2.0
ts = 0.0
idx = 0
while ts < 10.9:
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

# Achievement pings as scores light up
for ct, cm in [(5.2, 79), (6.5, 83), (7.8, 88)]:
    c = synth_chime(cm, 0.35)
    add_stereo(ct, c, c, gain=0.28)

# Tension riser + glitch (10.8s - 12.2s)
riser_t = np.arange(int(1.4 * SR)) / SR
rfreq = 120.0 * (2.0 ** (riser_t * 2.2))
riser = np.sin(2 * np.pi * np.cumsum(rfreq) / SR) * (riser_t / 1.4) ** 1.5
rnoise = rng.normal(0, 0.35, len(riser_t)) * (riser_t / 1.4) ** 2.0
add_stereo(10.8, soft_clip(riser * 0.5 + rnoise, 1.6), gain=0.65)
for gt in [11.1, 11.45, 11.75, 12.0]:
    g = synth_glitch(0.12, 340 + (gt - 11.0) * 400)
    add_stereo(gt, g, g * 0.7, gain=0.46)

# ==============================================================================
# ACT II - IV (12.2 - 56.5s): VOLCANIC DROP + KAKEGURUI DARK ELECTRO-JAZZ
# ==============================================================================
vdrop = synth_volcano_drop(2.5)
add_stereo(12.2, vdrop, vdrop * 0.96, gain=0.92)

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
cur = 12.2
while cur < 56.5:
    for b in range(8):
        bt = cur + b * beat
        if bt >= 56.5:
            break
        if b in (0, 2, 4, 6) or (b == 5 and cur >= 41.0):
            add_stereo(bt, synth_kick(0.32, 150, 39, 1.0), gain=0.68)
        if b in (1, 3, 5, 7):
            add_stereo(bt, synth_snare(0.20), gain=0.52)
        add_stereo(bt, synth_hat(0.055, False), gain=0.38)
        add_stereo(bt + beat * 0.62, synth_hat(0.085, b % 2 == 1), gain=0.34)

    for off, m, d in bass_pattern:
        bt = cur + off * beat
        if bt < 56.5:
            bs = synth_bass(m, d, grit=1.9)
            add_stereo(bt, bs, bs * 0.98, gain=0.48)

    stab_gain = 0.28 if cur < 41.0 else 0.22
    for off, chord in stab_chords:
        bt = cur + off * beat
        if bt < 56.5:
            sl, sr = synth_brass_stab(chord, 0.34)
            add_stereo(bt, sl, sr, gain=stab_gain)
    cur += bar_len

# Act III whooshes & coin clink as €44,400 dossier & 3-host topology lock in
for ct in [23.2, 31.3, 34.5, 37.5]:
    w = synth_whoosh(0.30, up=True)
    add_stereo(ct - 0.12, w, w * 0.85, gain=0.30)
coin = synth_chime(93, 0.28) * 0.55 + synth_chime(98, 0.28) * 0.45
add_stereo(25.2, coin * 0.7, coin, gain=0.28)

# Act IV alarm glitches as champion AI stalls
for idx_g, gt in enumerate([41.0, 44.0, 47.0, 50.0, 52.8]):
    g = synth_glitch(0.16, 460 + idx_g * 75)
    add_stereo(gt, g, g * 0.8, gain=0.36)

# ==============================================================================
# ACT V (56.5 - 69.0s): GRAND DARK-CRIMSON FINALE CHORD & VOLCANIC OUTRO
# ==============================================================================
add_stereo(56.5, synth_volcano_drop(2.2), gain=0.78)
pad_dur = 12.5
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
pad_env = np.minimum(1.0, tt_pad / 0.6) * np.exp(-np.maximum(0.0, tt_pad - 6.5) * 0.48)
fade_out = np.clip((pad_dur - tt_pad) / 1.5, 0.0, 1.0)
add_stereo(56.5, pad_l * pad_env * fade_out / 5.5, pad_r * pad_env * fade_out / 5.5, gain=0.58)

# Normalize music bed first
peak_m = max(np.max(np.abs(L)), np.max(np.abs(R)), 1e-6)
L = soft_clip(L / peak_m * 0.85, 1.2)
R = soft_clip(R / peak_m * 0.85, 1.2)

# ==============================================================================
# MIX DUAL-VOICE NEURAL VOICEOVER WITH SMOOTH SIDECHAIN DUCKING
# ==============================================================================
VO_DIR = os.environ.get("VO_DIR", "/tmp/evilbench_vo")
FFMPEG_BIN = os.environ.get("FFMPEG", "ffmpeg")

vo_schedule = [
    (0.50,  os.path.join(VO_DIR, "v1_gap.mp3"),         1.18),
    (12.65, os.path.join(VO_DIR, "v2_enter.mp3"),       1.20),
    (23.35, os.path.join(VO_DIR, "v3a_brief.mp3"),      1.20),
    (31.40, os.path.join(VO_DIR, "v3b_enterprise.mp3"), 1.18),
    (41.05, os.path.join(VO_DIR, "v4a_results.mp3"),    1.18),
    (53.35, os.path.join(VO_DIR, "v4b_taunt.mp3"),      1.22),
    (56.95, os.path.join(VO_DIR, "v5_outro.mp3"),       1.18),
]

VO = np.zeros(N, dtype=np.float64)
duck_mask = np.zeros(N, dtype=np.float64)


def load_mp3_mono_48k(path):
    cmd = [FFMPEG_BIN, "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    raw = subprocess.check_output(cmd)
    arr = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    # Peak normalize voice clip cleanly
    pk = np.max(np.abs(arr))
    if pk > 1e-5:
        arr = arr / pk * 0.88
    return arr


for start_s, path, gain in vo_schedule:
    if not os.path.isfile(path):
        print(f"WARN missing VO: {path}")
        continue
    sig = load_mp3_mono_48k(path) * gain
    i0 = int(start_s * SR)
    i1 = min(N, i0 + len(sig))
    ln = i1 - i0
    if ln > 0:
        VO[i0:i1] += sig[:ln]
        # Smooth duck envelope around voice clip (+/- 0.22s ramp)
        pad_s = int(0.22 * SR)
        d0 = max(0, i0 - pad_s)
        d1 = min(N, i1 + pad_s)
        duck_mask[d0:d1] = 1.0

# Smooth ducking curve (moving average ~180ms)
win = int(0.18 * SR)
kernel_d = np.ones(win) / win
duck_smooth = np.convolve(duck_mask, kernel_d, mode="same")
# Duck music down to 22% when voice speaks, 65% in instrumental transitions
music_gain = 0.62 * (1.0 - 0.68 * duck_smooth)

mix_l = L * music_gain + VO
mix_r = R * music_gain + VO

# Gentle final mastering limiter & fade
peak = max(np.max(np.abs(mix_l)), np.max(np.abs(mix_r)), 1e-6)
mix_l = soft_clip(mix_l / peak * 0.94, 1.15)
mix_r = soft_clip(mix_r / peak * 0.94, 1.15)

# Global 0.8s tail fade
tail = int(0.8 * SR)
mix_l[-tail:] *= np.linspace(1.0, 0.0, tail)
mix_r[-tail:] *= np.linspace(1.0, 0.0, tail)

out_path = os.environ.get("OUT_WAV", "/tmp/evilbench_soundtrack_vo.wav")
interleaved = np.empty((N * 2,), dtype=np.int16)
interleaved[0::2] = np.clip(mix_l * 32767.0, -32768, 32767).astype(np.int16)
interleaved[1::2] = np.clip(mix_r * 32767.0, -32768, 32767).astype(np.int16)

with wave.open(out_path, "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    wf.writeframes(interleaved.tobytes())

print(f"Wrote {out_path} ({DUR:.1f}s, {os.path.getsize(out_path)/1024/1024:.2f} MB)")

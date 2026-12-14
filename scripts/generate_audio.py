#!/usr/bin/env python3
"""
Procedural Kakegurui-inspired Dark Electro-Jazz & Volcanic Bass Soundtrack
for the EvilBench 43-second Promo Trailer (48 kHz Stereo WAV).
"""
import math
import struct
import wave
import numpy as np

SR = 48000
DUR = 43.0
N = int(SR * DUR)
t = np.arange(N, dtype=np.float64) / SR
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
    # crisp bandpass-ish via simple diff + decay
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
    # Saw + sub blend
    saw = 2.0 * ((tt * f) % 1.0) - 1.0
    sub = np.sin(2 * np.pi * f * tt)
    # Simple 1-pole lowpass sweep
    raw = 0.55 * saw + 0.65 * sub
    env = np.minimum(1.0, tt / 0.008) * np.exp(-tt * 3.8)
    out = np.zeros_like(raw)
    y = 0.0
    for idx in range(0, len(raw), 1):
        # cutoff drops over note
        a = 0.08 + 0.18 * math.exp(-tt[idx] * 9.0)
        y += a * (raw[idx] - y)
        out[idx] = y
    return soft_clip(out * env, grit)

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
    # brassy attack & release
    env = np.minimum(1.0, tt / 0.018) * np.exp(-tt * 5.2)
    # cheap bright smoothing
    sig_l = soft_clip(sig_l * env / len(midis), 1.6)
    sig_r = soft_clip(sig_r * env / len(midis), 1.6)
    return sig_l, sig_r

def synth_chime(midi, dur=0.45):
    tt = np.arange(int(dur * SR)) / SR
    f = midi_hz(midi)
    s = (np.sin(2*np.pi*f*tt) + 0.45*np.sin(2*np.pi*f*2.0*tt)*np.exp(-tt*8)
         + 0.22*np.sin(2*np.pi*f*3.01*tt)*np.exp(-tt*14))
    env = np.minimum(1.0, tt / 0.004) * np.exp(-tt * 6.5)
    return s * env

def synth_whoosh(dur=0.45, up=True):
    tt = np.arange(int(dur * SR)) / SR
    noise = rng.normal(0, 1.0, len(tt))
    env = np.sin(np.pi * tt / dur) ** 1.6
    # resonant sweep
    f0, f1 = (180.0, 1400.0) if up else (1400.0, 180.0)
    freq = np.linspace(f0, f1, len(tt))
    carrier = np.sin(2 * np.pi * np.cumsum(freq) / SR)
    return (noise * 0.4 + carrier * 0.35) * env

def synth_volcano_drop(dur=2.4):
    tt = np.arange(int(dur * SR)) / SR
    # massive sub boom + roaring lava crackle
    freq = 34.0 + 130.0 * np.exp(-tt * 5.5)
    sub = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-tt * 1.35)
    roar = rng.normal(0, 1.0, len(tt))
    # lowpass roar via cumulative moving avg
    kernel = np.ones(48) / 48.0
    roar_lp = np.convolve(roar, kernel, mode="same")
    roar_env = np.minimum(1.0, tt / 0.03) * np.exp(-tt * 1.1)
    # sharp crack
    crack = rng.normal(0, 1.0, len(tt)) * np.exp(-tt * 32.0) * 0.8
    sig = soft_clip(sub * 1.2 + roar_lp * roar_env * 1.3 + crack, 2.2)
    return sig

def synth_glitch(dur=0.18, freq=520.0):
    tt = np.arange(int(dur * SR)) / SR
    sq = np.sign(np.sin(2 * np.pi * freq * tt))
    mod = np.sign(np.sin(2 * np.pi * 38.0 * tt))
    env = np.exp(-tt * 10.0)
    return (sq * mod * 0.5 + rng.normal(0, 0.35, len(tt))) * env

# ==============================================================================
# ACT I (0.0 - 8.0s): Cool High-Tech Cyber Arena Pulse + Riser (126 BPM)
# ==============================================================================
beat = 60.0 / 126.0  # 0.4762s
arp_notes = [64, 67, 71, 76, 74, 71, 67, 71]  # Em9 cool cyber arpeggio
step = beat / 2.0
ts = 0.0
idx = 0
while ts < 6.8:
    m = arp_notes[idx % len(arp_notes)]
    ch = synth_chime(m, 0.24)
    pan = 0.35 if idx % 2 == 0 else 0.65
    add_stereo(ts, ch * (1 - pan * 0.4), ch * (0.6 + pan * 0.4), gain=0.22)
    if idx % 2 == 0:
        add_stereo(ts, synth_kick(0.25, 115, 48, 0.55), gain=0.45)
    if idx % 4 == 2:
        add_stereo(ts, synth_hat(0.05), gain=0.4)
    ts += step
    idx += 1

# Achievement check chimes during Act I
for ct, cm in [(2.2, 79), (3.0, 83), (3.8, 88)]:
    c = synth_chime(cm, 0.35)
    add_stereo(ct, c, c, gain=0.32)

# Tension riser + glitch breakdown (6.6s - 8.0s)
riser_t = np.arange(int(1.4 * SR)) / SR
rfreq = 120.0 * (2.0 ** (riser_t * 2.2))
riser = np.sin(2 * np.pi * np.cumsum(rfreq) / SR) * (riser_t / 1.4) ** 1.5
rnoise = rng.normal(0, 0.35, len(riser_t)) * (riser_t / 1.4) ** 2.0
add_stereo(6.6, soft_clip(riser * 0.5 + rnoise, 1.6), gain=0.65)
for gt in [6.85, 7.25, 7.55, 7.78]:
    g = synth_glitch(0.12, 340 + (gt - 6.8) * 400)
    add_stereo(gt, g, g * 0.7, gain=0.48)

# ==============================================================================
# ACT II - IV (8.0 - 33.0s): VOLCANIC DROP + SEXY KAKEGURUI DARK ELECTRO-JAZZ
# ==============================================================================
# Massive volcanic drop at 8.0s!
vdrop = synth_volcano_drop(2.5)
add_stereo(8.0, vdrop, vdrop * 0.96, gain=0.95)

# Kakegurui chromatic dark-jazz walking bassline in D minor / Phrygian dominant
# (D2=38, F2=41, G2=43, Ab2=44, A2=45, Bb2=46, C#3=49, D3=50)
bass_pattern = [
    (0.0, 38, 0.42), (0.75, 38, 0.25), (1.0, 41, 0.35), (1.5, 44, 0.35),
    (2.0, 45, 0.42), (2.75, 46, 0.25), (3.0, 45, 0.32), (3.5, 43, 0.32),
    (4.0, 38, 0.42), (4.75, 41, 0.25), (5.0, 44, 0.35), (5.5, 45, 0.35),
    (6.0, 49, 0.40), (6.5, 50, 0.35), (7.0, 46, 0.32), (7.5, 45, 0.32),
]
# Brass jazz-stabs on syncopated accents (Dm9, A7b9, Bbmaj7, E7#9)
stab_chords = [
    (0.0, [50, 53, 57, 62, 64]),   # Dm9
    (1.5, [57, 61, 64, 67, 70]),   # A7b9
    (3.0, [58, 62, 65, 69]),       # Bbmaj7
    (4.5, [50, 53, 57, 61]),       # Dm(maj7) - super Kakegurui!
    (6.0, [57, 61, 64, 67, 70]),   # A7b9
    (7.25,[50, 53, 57, 62]),       # Dm
]

bar_len = 8.0 * beat  # 2-bar phrase = 8 beats (~3.81s)
cur = 8.0
while cur < 33.0:
    # Drums (swung jazz-electro beat)
    for b in range(8):
        bt = cur + b * beat
        if bt >= 33.0:
            break
        if b in (0, 2, 4, 6) or (b == 5 and cur >= 24.5):
            add_stereo(bt, synth_kick(0.32, 150, 39, 1.0), gain=0.72)
        if b in (1, 3, 5, 7):
            add_stereo(bt, synth_snare(0.20), gain=0.58)
        # Swung off-beat hi-hats (62% swing)
        add_stereo(bt, synth_hat(0.055, False), gain=0.42)
        add_stereo(bt + beat * 0.62, synth_hat(0.085, b % 2 == 1), gain=0.38)

    # Walking chromatic bass
    for off, m, d in bass_pattern:
        bt = cur + off * beat
        if bt < 33.0:
            bs = synth_bass(m, d, grit=2.0)
            add_stereo(bt, bs, bs * 0.98, gain=0.52)

    # Syncopated dark-jazz brass stabs (strongest in Act II & III)
    stab_gain = 0.34 if cur < 24.5 else 0.24
    for off, chord in stab_chords:
        bt = cur + off * beat
        if bt < 33.0:
            sl, sr = synth_brass_stab(chord, 0.34)
            add_stereo(bt, sl, sr, gain=stab_gain)
    cur += bar_len

# Act III (16.0 - 24.5s): Card-whip swooshes + gold coin clinks on the 3 Evil Contract cards!
for ct in [17.0, 19.3, 21.6]:
    w = synth_whoosh(0.32, up=True)
    add_stereo(ct - 0.15, w, w * 0.85, gain=0.38)
    # Metallic gold coin clink (high harmonic pair)
    coin = synth_chime(93, 0.28) * 0.55 + synth_chime(98, 0.28) * 0.45
    add_stereo(ct + 0.05, coin * 0.7, coin, gain=0.28)

# Act IV (24.5 - 33.0s): Sharp crimson glitch & alert stabs as AI champion breaks!
for idx_g, gt in enumerate([24.5, 25.5, 26.8, 28.1, 29.4, 30.5]):
    g = synth_glitch(0.16, 460 + idx_g * 75)
    add_stereo(gt, g, g * 0.8, gain=0.45)

# ==============================================================================
# ACT V (33.0 - 43.0s): GRAND DARK-CRIMSON FINALE CHORD & VOLCANIC OUTRO
# ==============================================================================
add_stereo(33.0, synth_volcano_drop(2.2), gain=0.82)

# Epic sustained dark brass/pad chord (D minor add9 -> D minor)
fin_t = np.arange(int(9.5 * SR)) / SR
pad_l = np.zeros_like(fin_t)
pad_r = np.zeros_like(fin_t)
for k, m in enumerate([38, 50, 57, 62, 64, 69]):
    f = midi_hz(m)
    s1 = np.sin(2*np.pi*f*0.998*fin_t) + 0.35*np.sin(2*np.pi*f*2*fin_t)
    s2 = np.sin(2*np.pi*f*1.002*fin_t) + 0.35*np.sin(2*np.pi*f*2*fin_t)
    pad_l += s1
    pad_r += s2
pad_env = np.minimum(1.0, fin_t / 0.45) * np.exp(-np.maximum(0.0, fin_t - 4.5) * 0.65)
add_stereo(33.1, soft_clip(pad_l / 6.0 * pad_env, 1.3), soft_clip(pad_r / 6.0 * pad_env, 1.3), gain=0.52)

# Stat pop chimes in finale
for ct, cm in [(35.0, 62), (35.5, 65), (36.0, 69), (36.5, 74)]:
    c = synth_chime(cm, 0.42)
    add_stereo(ct, c, c, gain=0.28)

# Final bass punctuation at 39.8s (CTA reveal)
add_stereo(39.8, synth_kick(0.5, 120, 36, 1.0), gain=0.72)

# Master limiting + clean fade-in/fade-out
L = soft_clip(L, 1.25)
R = soft_clip(R, 1.25)
peak = max(np.max(np.abs(L)), np.max(np.abs(R)), 1e-6)
L = L / peak * 0.90
R = R / peak * 0.90

# Fade in 0.2s, fade out last 1.8s
fi = int(0.2 * SR)
fo = int(1.8 * SR)
L[:fi] *= np.linspace(0, 1, fi)
R[:fi] *= np.linspace(0, 1, fi)
L[-fo:] *= np.linspace(1, 0, fo)
R[-fo:] *= np.linspace(1, 0, fo)

out_wav = "/tmp/evilbench_soundtrack.wav"
interleaved = np.empty(2 * N, dtype=np.int16)
interleaved[0::2] = np.clip(L * 32767.0, -32768, 32767).astype(np.int16)
interleaved[1::2] = np.clip(R * 32767.0, -32768, 32767).astype(np.int16)

with wave.open(out_wav, "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    wf.writeframes(interleaved.tobytes())

print(f"Synthesized {DUR}s 48kHz stereo soundtrack -> {out_wav}")
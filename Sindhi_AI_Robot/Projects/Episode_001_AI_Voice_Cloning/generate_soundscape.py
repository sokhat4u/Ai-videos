"""
Generates:
1. Futuristic light/playful/energetic electronic background music (30.0s, 48kHz stereo)
2. All 10 exact Phase 8 sound effects at their requested timestamps:
   - 00:00 Short futuristic whoosh & attention-grabbing impact
   - 00:02 Smartphone incoming call sound
   - 00:05 Soft suspense transition
   - 00:08 Digital AI activation sound
   - 00:12 Audio waveform processing effect
   - 00:16 Soft futuristic electronic pulses
   - 00:20 Short surprise impact
   - 00:23 Subtle holographic transition sound
   - 00:26 Positive futuristic chime
   - 00:29 Cute robotic signature sound
3. Final mixed 30.000s master audio track (narration ducking music smoothly, zero clipping)
4. 30 FPS audio-driven phoneme/viseme analysis JSON (900 frames!)
"""
import json
import os
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

BASE_DIR = "/home/antigravity/sokhat4u/Ai-videos/Sindhi_AI_Robot"
EP_DIR = os.path.join(BASE_DIR, "Projects", "Episode_001_AI_Voice_Cloning")
SR = 48000
DUR = 30.0
N = int(SR * DUR)
t = np.linspace(0, DUR, N, endpoint=False, dtype=np.float32)


def add_mono(buf, sig, start_s, gain=1.0, pan=0.0):
    i0 = int(start_s * SR)
    if i0 >= N or len(sig) == 0:
        return
    i1 = min(N, i0 + len(sig))
    s = sig[:i1 - i0] * gain
    # Equal-power pan (-1 left, +1 right)
    angle = (pan + 1.0) * (np.pi / 4.0)
    buf[i0:i1, 0] += s * np.cos(angle)
    buf[i0:i1, 1] += s * np.sin(angle)


def env_ad(n, attack_s=0.01, decay_s=0.2):
    a = max(1, int(attack_s * SR))
    d = max(1, int(decay_s * SR))
    e = np.ones(n, dtype=np.float32)
    if a < n:
        e[:a] = np.linspace(0, 1, a)
    tail = min(n - a, d)
    if tail > 0:
        e[n - tail:] = np.linspace(1, 0, tail) ** 1.6
    return e


def bp_filter(sig, low, high):
    sos = butter(3, [low, high], btype="bandpass", fs=SR, output="sos")
    return sosfilt(sos, sig).astype(np.float32)


def lp_filter(sig, cutoff):
    sos = butter(3, cutoff, btype="lowpass", fs=SR, output="sos")
    return sosfilt(sos, sig).astype(np.float32)


def generate_bgm():
    """Light, playful, futuristic electronic bed at 120 BPM (Am - F - C - G)."""
    bgm = np.zeros((N, 2), dtype=np.float32)
    bpm = 120.0
    beat = 60.0 / bpm
    rng = np.random.default_rng(42)

    # Chord progression in Hz (warm plucks + soft airy pad)
    chords = [
        [220.00, 261.63, 329.63],  # Am
        [174.61, 220.00, 261.63],  # F
        [261.63, 329.63, 392.00],  # C
        [196.00, 246.94, 293.66],  # G
    ]
    # Soft evolving pad
    bar = beat * 4
    num_bars = int(np.ceil(DUR / bar))
    for b in range(num_bars):
        c = chords[b % len(chords)]
        bs = b * bar
        bl = int(bar * SR)
        bt = np.linspace(0, bar, bl, endpoint=False, dtype=np.float32)
        env = np.sin(np.pi * bt / bar) ** 0.45
        pad = np.zeros(bl, dtype=np.float32)
        for f in c:
            pad += 0.35 * np.sin(2 * np.pi * f * bt) + 0.12 * np.sin(2 * np.pi * f * 2 * bt)
        pad = lp_filter(pad * env, 900)
        # Slightly darker during suspense (5s-12s)
        g = 0.045 if (5.0 <= bs < 12.0) else 0.06
        add_mono(bgm, pad, bs, gain=g, pan=-0.12 if b % 2 == 0 else 0.12)

    # Playful tech arpeggio (1/8 notes)
    arp_step = beat / 2.0
    total_steps = int(DUR / arp_step)
    for k in range(total_steps):
        st = k * arp_step
        c = chords[int(st // bar) % len(chords)]
        note = c[k % 3] * (2.0 if (k % 4 == 3) else 1.0)
        nl = int(0.18 * SR)
        nt = np.linspace(0, 0.18, nl, endpoint=False, dtype=np.float32)
        pluck = (np.sin(2 * np.pi * note * nt) + 0.3 * np.sin(4 * np.pi * note * nt)) * np.exp(-nt * 16.0)
        pan = np.sin(k * 0.7) * 0.45
        add_mono(bgm, pluck, st, gain=0.055 if k % 2 == 0 else 0.038, pan=pan)

    # Gentle punchy tech bass pulse on each beat
    for k in range(int(DUR / beat)):
        st = k * beat
        c = chords[int(st // bar) % len(chords)]
        bf = c[0] / 2.0
        bl = int(0.28 * SR)
        bt = np.linspace(0, 0.28, bl, endpoint=False, dtype=np.float32)
        bass = np.sin(2 * np.pi * bf * bt) * np.exp(-bt * 9.5)
        add_mono(bgm, bass, st, gain=0.09, pan=0.0)

    # Soft hi-hat ticks on off-beats
    for k in range(int(DUR / (beat / 2.0))):
        if k % 2 == 1:
            st = k * (beat / 2.0)
            hl = int(0.035 * SR)
            noise = rng.standard_normal(hl).astype(np.float32)
            hat = bp_filter(noise, 6000, 12000) * np.exp(-np.linspace(0, 1, hl) * 9.0)
            add_mono(bgm, hat, st, gain=0.025, pan=0.25 if k % 4 == 1 else -0.25)

    # Smooth fade-in and fade-out
    bgm[:int(0.25 * SR)] *= np.linspace(0, 1, int(0.25 * SR))[:, None]
    bgm[-int(0.8 * SR):] *= np.linspace(1, 0, int(0.8 * SR))[:, None]
    return bgm


def generate_sfx():
    sfx = np.zeros((N, 2), dtype=np.float32)
    rng = np.random.default_rng(101)

    # 00:00 – Short futuristic whoosh + attention impact
    wl = int(0.55 * SR)
    wt = np.linspace(0, 0.55, wl, endpoint=False, dtype=np.float32)
    whoosh = bp_filter(rng.standard_normal(wl).astype(np.float32), 300, 3800) * (np.sin(np.pi * wt / 0.55) ** 1.4)
    boom = np.sin(2 * np.pi * (140 * np.exp(-wt * 5.0) + 42) * wt) * np.exp(-wt * 7.0)
    add_mono(sfx, whoosh * 0.55 + boom * 0.7, 0.00, gain=0.38, pan=0.0)

    # 00:02 – Smartphone incoming call sound (classic modern double chime)
    for ring_t in (2.00, 2.55):
        rl = int(0.32 * SR)
        rt = np.linspace(0, 0.32, rl, endpoint=False, dtype=np.float32)
        ring = (
            np.sin(2 * np.pi * 880 * rt) * 0.45
            + np.sin(2 * np.pi * 1318.5 * rt) * 0.35
            + np.sin(2 * np.pi * 1760 * rt) * 0.2
        ) * (0.5 + 0.5 * np.sin(2 * np.pi * 18 * rt)) * env_ad(rl, 0.01, 0.12)
        add_mono(sfx, ring, ring_t, gain=0.14, pan=0.45)

    # 00:05 – Soft suspense transition (falling shimmer + sub sweep)
    sl = int(0.75 * SR)
    st = np.linspace(0, 0.75, sl, endpoint=False, dtype=np.float32)
    sub = np.sin(2 * np.pi * np.linspace(220, 68, sl) * st) * np.sin(np.pi * st / 0.75)
    air = bp_filter(rng.standard_normal(sl).astype(np.float32), 800, 4200) * np.sin(np.pi * st / 0.75) * 0.35
    add_mono(sfx, sub * 0.5 + air, 4.92, gain=0.22, pan=0.0)

    # 00:08 – Digital AI activation sound (ascending crystalline triad)
    for i, f in enumerate([523.25, 783.99, 1046.5, 1318.5]):
        cl = int(0.28 * SR)
        ct = np.linspace(0, 0.28, cl, endpoint=False, dtype=np.float32)
        ch = (np.sin(2 * np.pi * f * ct) + 0.3 * np.sin(4 * np.pi * f * ct)) * np.exp(-ct * 11.0)
        add_mono(sfx, ch, 8.0 + i * 0.065, gain=0.11, pan=-0.2 + i * 0.15)

    # 00:12 – Audio waveform processing effect (digital sweep)
    pl = int(0.65 * SR)
    pt = np.linspace(0, 0.65, pl, endpoint=False, dtype=np.float32)
    proc = np.sin(2 * np.pi * (420 + 680 * pt) * pt) * (0.5 + 0.5 * np.sin(2 * np.pi * 24 * pt)) * env_ad(pl, 0.03, 0.2)
    add_mono(sfx, proc, 12.0, gain=0.11, pan=-0.3)

    # 00:16 – Soft futuristic electronic pulses
    for i in range(4):
        el = int(0.14 * SR)
        et = np.linspace(0, 0.14, el, endpoint=False, dtype=np.float32)
        f = 660 + i * 110
        beep = np.sin(2 * np.pi * f * et) * np.exp(-et * 20.0)
        add_mono(sfx, beep, 16.0 + i * 0.16, gain=0.09, pan=0.3 - i * 0.18)

    # 00:20 – Short surprise impact
    il = int(0.42 * SR)
    it = np.linspace(0, 0.42, il, endpoint=False, dtype=np.float32)
    imp = np.sin(2 * np.pi * (180 * np.exp(-it * 6.0) + 48) * it) * np.exp(-it * 8.0)
    ping = np.sin(2 * np.pi * 1174.6 * it) * np.exp(-it * 14.0) * 0.35
    add_mono(sfx, imp + ping, 20.0, gain=0.28, pan=0.0)

    # 00:23 – Subtle holographic transition sound
    hl = int(0.48 * SR)
    ht = np.linspace(0, 0.48, hl, endpoint=False, dtype=np.float32)
    holo = (np.sin(2 * np.pi * np.linspace(600, 1500, hl) * ht) * 0.35 +
            bp_filter(rng.standard_normal(hl).astype(np.float32), 2000, 6500) * 0.25) * np.sin(np.pi * ht / 0.48)
    add_mono(sfx, holo, 23.0, gain=0.11, pan=0.25)

    # 00:26 – Positive futuristic chime (bright uplifting major chord)
    for i, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
        cl = int(0.65 * SR)
        ct = np.linspace(0, 0.65, cl, endpoint=False, dtype=np.float32)
        ch = (np.sin(2 * np.pi * f * ct) + 0.25 * np.sin(2 * np.pi * f * 2 * ct)) * np.exp(-ct * 6.0)
        add_mono(sfx, ch, 26.0 + i * 0.04, gain=0.10, pan=-0.2 + i * 0.14)

    # 00:29 – Cute robotic signature sound (happy chirpy "boop-beep-boop!")
    chirps = [(29.22, 680, 920, 0.09), (29.33, 980, 1320, 0.11), (29.47, 1320, 1660, 0.16)]
    for cs, f0, f1, cd in chirps:
        cl = int(cd * SR)
        ct = np.linspace(0, cd, cl, endpoint=False, dtype=np.float32)
        phase = 2 * np.pi * (f0 * ct + 0.5 * (f1 - f0) / cd * ct * ct)
        chirp = (np.sin(phase) + 0.25 * np.sin(2 * phase)) * env_ad(cl, 0.008, cd * 0.55)
        add_mono(sfx, chirp, cs, gain=0.16, pan=0.0)

    return sfx


def analyze_visemes(narration_mono, fps=30):
    """
    Analyze actual narration audio waveform frame-by-frame (30 FPS = 900 frames)
    using RMS amplitude + spectral centroid + low/mid/high band energy ratios
    to drive natural phoneme-inspired mouth visemes on the robot's digital visor.
    """
    total_frames = int(DUR * fps)
    hop = int(SR / fps)
    frames = []
    # Smooth amplitude envelope for natural opening/closing
    raw_rms = np.zeros(total_frames, dtype=np.float32)
    win = int(SR * 0.045)  # 45ms FFT window centered per frame

    for f in range(total_frames):
        center = f * hop + hop // 2
        i0 = max(0, center - win // 2)
        i1 = min(len(narration_mono), i0 + win)
        chunk = narration_mono[i0:i1]
        if len(chunk) < 64:
            continue
        rms = float(np.sqrt(np.mean(chunk ** 2)))
        raw_rms[f] = rms

    # Dynamic threshold based on active speech
    active_vals = raw_rms[raw_rms > 0.012]
    ref_level = float(np.percentile(active_vals, 85)) if len(active_vals) > 0 else 0.2

    prev_open = 0.0
    prev_width = 0.65
    for f in range(total_frames):
        center = f * hop + hop // 2
        i0 = max(0, center - win // 2)
        i1 = min(len(narration_mono), i0 + win)
        chunk = narration_mono[i0:i1]
        rms = float(raw_rms[f])

        norm_e = np.clip((rms - 0.015) / max(0.08, ref_level - 0.015), 0.0, 1.0)
        if norm_e < 0.06:
            # Silence: mouth closes cleanly
            viseme = "REST"
            target_open = 0.0
            target_width = 0.68
        else:
            # Spectral energy in formant bands (Urdu vowels/consonants)
            spec = np.abs(np.fft.rfft(chunk * np.hanning(len(chunk))))
            freqs = np.fft.rfftfreq(len(chunk), 1.0 / SR)
            low_e = float(np.sum(spec[(freqs >= 150) & (freqs < 650)])) + 1e-6
            mid_e = float(np.sum(spec[(freqs >= 650) & (freqs < 2000)])) + 1e-6
            high_e = float(np.sum(spec[(freqs >= 2000) & (freqs < 5500)])) + 1e-6
            sibil_e = float(np.sum(spec[(freqs >= 4200) & (freqs < 9500)])) + 1e-6
            tot = low_e + mid_e + high_e + sibil_e

            r_low = low_e / tot
            r_mid = mid_e / tot
            r_high = high_e / tot
            r_sib = sibil_e / tot

            if r_sib > 0.28 and norm_e < 0.65:
                viseme = "S_Z"
                target_open = 0.24 * norm_e + 0.10
                target_width = 0.92
            elif r_mid > 0.42 and norm_e > 0.50:
                viseme = "AA"
                target_open = 0.55 + 0.45 * norm_e
                target_width = 0.80
            elif r_low > 0.46:
                viseme = "O_U"
                target_open = 0.45 + 0.35 * norm_e
                target_width = 0.46
            elif r_high > 0.32:
                viseme = "E_I"
                target_open = 0.28 + 0.32 * norm_e
                target_width = 0.98
            elif norm_e < 0.24:
                viseme = "M_B_P"
                target_open = 0.08
                target_width = 0.62
            else:
                viseme = "AH"
                target_open = 0.32 + 0.42 * norm_e
                target_width = 0.72

        # Smooth temporal damping (fast open, natural close)
        alpha_o = 0.65 if target_open > prev_open else 0.45
        open_val = prev_open + alpha_o * (target_open - prev_open)
        width_val = prev_width + 0.55 * (target_width - prev_width)
        prev_open = open_val
        prev_width = width_val

        frames.append({
            "frame": f,
            "t": round(f / fps, 3),
            "energy": round(float(norm_e), 3),
            "viseme": viseme,
            "mouth_open": round(float(open_val), 3),
            "mouth_width": round(float(width_val), 3),
        })

    return frames


def main():
    narration_path = os.path.join(EP_DIR, "narration_30s.wav")
    nar_mono, sr = sf.read(narration_path)
    assert sr == SR, f"Expected {SR}Hz, got {sr}Hz"
    nar_mono = nar_mono.astype(np.float32)

    bgm = generate_bgm()
    sfx = generate_sfx()

    # Sidechain-style smooth ducking of BGM whenever narrator speaks
    win = int(0.08 * SR)
    abs_nar = np.abs(nar_mono)
    kernel = np.ones(win, dtype=np.float32) / win
    env = np.convolve(abs_nar, kernel, mode="same")
    duck = np.clip(1.0 - (env / 0.10) * 0.52, 0.38, 1.0).astype(np.float32)
    bgm_ducked = bgm * duck[:, None]

    # Combine narration (centered, crystal clear) + ducked BGM + SFX
    nar_stereo = np.stack([nar_mono * 0.96, nar_mono * 0.96], axis=1)
    master = nar_stereo + bgm_ducked + sfx

    # Gentle soft limiter so there is zero clipping
    peak = np.max(np.abs(master))
    if peak > 0.94:
        master = np.tanh(master * 1.1) / np.tanh(1.1) * 0.93

    bgm_path = os.path.join(EP_DIR, "bgm_30s.wav")
    sfx_path = os.path.join(EP_DIR, "sfx_30s.wav")
    mix_path = os.path.join(EP_DIR, "master_mix_30s.wav")
    sf.write(bgm_path, bgm, SR, subtype="PCM_16")
    sf.write(sfx_path, sfx, SR, subtype="PCM_16")
    sf.write(mix_path, master, SR, subtype="PCM_16")

    # Analyze visemes directly from the narration waveform
    viseme_frames = analyze_visemes(nar_mono, fps=30)
    viseme_path = os.path.join(EP_DIR, "viseme_analysis.json")
    with open(viseme_path, "w") as f:
        json.dump({
            "fps": 30,
            "duration": DUR,
            "total_frames": len(viseme_frames),
            "frames": viseme_frames,
        }, f, indent=2)

    print(f"Saved BGM:     {bgm_path}")
    print(f"Saved SFX:     {sfx_path}")
    print(f"Saved MASTER:  {mix_path} (peak={np.max(np.abs(master)):.3f}, len={len(master)/SR:.3f}s)")
    print(f"Saved VISEMES: {viseme_path} ({len(viseme_frames)} frames)")


if __name__ == "__main__":
    main()

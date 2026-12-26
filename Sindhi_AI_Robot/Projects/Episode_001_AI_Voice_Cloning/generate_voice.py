import asyncio
import json
import os
import subprocess
import numpy as np
import soundfile as sf
import edge_tts

BASE_DIR = "/home/antigravity/sokhat4u/Ai-videos/Sindhi_AI_Robot"
VOICE_DIR = os.path.join(BASE_DIR, "Voice")
EP_DIR = os.path.join(BASE_DIR, "Projects", "Episode_001_AI_Voice_Cloning")
SEG_DIR = os.path.join(EP_DIR, "audio_segments")
os.makedirs(VOICE_DIR, exist_ok=True)
os.makedirs(SEG_DIR, exist_ok=True)

VOICE = "ur-PK-UzmaNeural"

# Each segment maps EXACTLY to Phase 4 script.
# Urdu Nastaliq is fed to TTS strictly for authentic Pakistani Urdu pronunciation.
# Roman Urdu is preserved verbatim for transcript & on-screen subtitles.
SEGMENTS = [
    {
        "id": "seg1_hook",
        "start_target": 0.15,
        "window_end": 4.95,
        "emotion": "surprise_excited",
        "rate": "+12%",
        "pitch": "+22Hz",
        "tts_text": "سوچو! اگر کل صبح کوئی آپ کی ہی آواز میں آپ کے گھر والوں کو فون کرے۔۔۔ تو؟",
        "roman_text": "Socho! Agar kal subah koi aapki hi awaaz mein aapke ghar walon ko phone kare… toh?",
        "words_roman": [
            "Socho!", "Agar", "kal", "subah", "koi", "aapki", "hi", "awaaz",
            "mein", "aapke", "ghar", "walon", "ko", "phone", "kare…", "toh?"
        ],
    },
    {
        "id": "seg2_suspense",
        "start_target": 5.10,
        "window_end": 11.85,
        "emotion": "suspense_mysterious",
        "rate": "+2%",
        "pitch": "+16Hz",
        "tts_text": "حیران مت ہونا! آج آرٹیفیشل انٹیلیجنس کسی کی بھی آواز کی نقل کر سکتی ہے!",
        "roman_text": "Hairaan mat hona! Aaj Artificial Intelligence kisi ki bhi awaaz ki nakal kar sakti hai!",
        "words_roman": [
            "Hairaan", "mat", "hona!", "Aaj", "Artificial", "Intelligence",
            "kisi", "ki", "bhi", "awaaz", "ki", "nakal", "kar", "sakti", "hai!"
        ],
    },
    {
        "id": "seg3_explain",
        "start_target": 12.10,
        "window_end": 19.70,
        "emotion": "explanation_enthusiastic",
        "rate": "+4%",
        "pitch": "+19Hz",
        "tts_text": "بس کچھ سیکنڈز کی ریکارڈنگ سے، اے آئی آپ جیسی آواز جنریٹ کر سکتی ہے!",
        "roman_text": "Bas kuch seconds ki recording se AI aap jaisi awaaz generate kar sakti hai!",
        "words_roman": [
            "Bas", "kuch", "seconds", "ki", "recording", "se", "AI",
            "aap", "jaisi", "awaaz", "generate", "kar", "sakti", "hai!"
        ],
    },
    {
        "id": "seg4_reveal",
        "start_target": 20.10,
        "window_end": 25.80,
        "emotion": "reveal_dramatic",
        "rate": "+2%",
        "pitch": "+17Hz",
        "tts_text": "یعنی فون پر آواز آپ کی ہو سکتی ہے۔۔۔ لیکن بولنے والا کوئی اور!",
        "roman_text": "Yaani phone par awaaz aapki ho sakti hai… lekin bolne wala koi aur!",
        "words_roman": [
            "Yaani", "phone", "par", "awaaz", "aapki", "ho", "sakti", "hai…",
            "lekin", "bolne", "wala", "koi", "aur!"
        ],
    },
    {
        "id": "seg5_ending",
        "start_target": 26.05,
        "window_end": 29.85,
        "emotion": "ending_cheerful",
        "rate": "+18%",
        "pitch": "+24Hz",
        "tts_text": "اس لیے ہمیشہ ویریفائی کرنا! ٹیکنالوجی کمال ہے، مگر ہوشیار رہنا بھی ضروری ہے!",
        "roman_text": "Isliye hamesha verify karna! Technology kamaal hai… magar hoshiyar rehna bhi zaroori hai!",
        "words_roman": [
            "Isliye", "hamesha", "verify", "karna!", "Technology", "kamaal", "hai…",
            "magar", "hoshiyar", "rehna", "bhi", "zaroori", "hai!"
        ],
    },
]

SR = 48000
DURATION = 30.0


async def synth_segment(seg):
    raw_mp3 = os.path.join(SEG_DIR, f"{seg['id']}_raw.mp3")
    wav_path = os.path.join(SEG_DIR, f"{seg['id']}.wav")
    comm = edge_tts.Communicate(
        seg["tts_text"],
        VOICE,
        rate=seg["rate"],
        pitch=seg["pitch"],
    )
    word_events = []
    with open(raw_mp3, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                word_events.append({
                    "text": chunk["text"],
                    "offset_s": chunk["offset"] / 10_000_000.0,
                    "duration_s": chunk["duration"] / 10_000_000.0,
                })

    # Convert to 48kHz mono WAV and trim leading/trailing dead silence
    tmp_wav = os.path.join(SEG_DIR, f"{seg['id']}_tmp.wav")
    subprocess.run([
        "ffmpeg", "-y", "-i", raw_mp3,
        "-af", "silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.04,areverse,silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.06,areverse",
        "-ar", str(SR), "-ac", "1", tmp_wav
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    data, _ = sf.read(tmp_wav)
    dur = len(data) / SR
    max_dur = seg["window_end"] - seg["start_target"]

    # Gently pitch/tempo fit if segment exceeds its allotted scene window
    # Also apply subtle warmth & brightness EQ for a pleasant youthful narrator sound
    atempo = 1.0
    if dur > max_dur:
        atempo = min(1.38, dur / max_dur * 1.02)

    af_chain = []
    if atempo > 1.005:
        af_chain.append(f"atempo={atempo:.4f}")
    # Warm youthful presence EQ + gentle compression (never harsh/metallic)
    af_chain.extend([
        "highpass=f=95",
        "equalizer=f=320:t=q:w=1.2:g=1.5",
        "equalizer=f=3400:t=q:w=1.0:g=2.5",
        "equalizer=f=7500:t=q:w=1.5:g=1.8",
        "acompressor=threshold=-18dB:ratio=2.5:attack=8:release=80:makeup=2dB",
    ])
    subprocess.run([
        "ffmpeg", "-y", "-i", tmp_wav,
        "-af", ",".join(af_chain),
        "-ar", str(SR), "-ac", "1", wav_path
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    final_data, _ = sf.read(wav_path)
    final_dur = len(final_data) / SR
    print(f"[{seg['id']}] raw={dur:.2f}s max={max_dur:.2f}s atempo={atempo:.2f} final={final_dur:.2f}s words={len(word_events)}")
    return final_data, final_dur, word_events


def distribute_roman_words(words_roman, start_s, dur_s, audio_seg):
    """Map Roman Urdu words precisely to non-silent energy regions within the segment."""
    hop = int(SR * 0.01)  # 10ms
    rms = np.array([
        np.sqrt(np.mean(audio_seg[i:i+hop]**2))
        for i in range(0, max(1, len(audio_seg) - hop), hop)
    ])
    if len(rms) == 0:
        rms = np.ones(1)
    thresh = np.percentile(rms, 20) * 1.4
    active_idx = np.where(rms > max(thresh, 0.015))[0]
    speech_start = (active_idx[0] * 0.01) if len(active_idx) > 0 else 0.0
    speech_end = (active_idx[-1] * 0.01) if len(active_idx) > 0 else dur_s
    span = max(0.3, speech_end - speech_start)

    # Weight word durations by character/vowel count + pause after punctuation
    weights = []
    for w in words_roman:
        clean = w.strip(".,!?…")
        base = max(1.8, len(clean) ** 0.85)
        if w.endswith(("!", "?", "…")):
            base += 1.6
        elif w.endswith(","):
            base += 0.9
        weights.append(base)
    total_w = sum(weights)

    out = []
    cur = start_s + speech_start
    for w, wt in zip(words_roman, weights):
        wd = span * (wt / total_w)
        # Slightly shorten speaking part when trailing punctuation adds a pause
        speak_d = wd * (0.76 if w.endswith(("!", "?", "…")) else 0.94)
        out.append({
            "word": w,
            "start": round(cur, 3),
            "end": round(cur + speak_d, 3),
        })
        cur += wd
    return out


async def main():
    master = np.zeros(int(SR * DURATION), dtype=np.float32)
    metadata = []

    for seg in SEGMENTS:
        data, dur, word_events = await synth_segment(seg)
        # Center nicely inside scene window if there is breathing room
        s0 = seg["start_target"]
        idx0 = int(s0 * SR)
        idx1 = min(len(master), idx0 + len(data))
        seg_len = idx1 - idx0
        master[idx0:idx1] += data[:seg_len].astype(np.float32)

        roman_timings = distribute_roman_words(seg["words_roman"], s0, seg_len / SR, data[:seg_len])
        metadata.append({
            "id": seg["id"],
            "emotion": seg["emotion"],
            "start": round(s0, 3),
            "end": round(s0 + seg_len / SR, 3),
            "duration": round(seg_len / SR, 3),
            "roman_text": seg["roman_text"],
            "tts_text": seg["tts_text"],
            "words": roman_timings,
        })

    # Normalize peak to -1.5 dBFS cleanly
    peak = np.max(np.abs(master))
    if peak > 0:
        master = master * (0.84 / peak)

    narration_wav = os.path.join(EP_DIR, "narration_30s.wav")
    sf.write(narration_wav, master, SR, subtype="PCM_16")

    # Save reusable voice reference sample (first 12s)
    voice_ref_wav = os.path.join(VOICE_DIR, "voice_reference_audio.wav")
    sf.write(voice_ref_wav, master[:SR * 12], SR, subtype="PCM_16")

    meta_path = os.path.join(EP_DIR, "narration_timings.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump({
            "voice": VOICE,
            "sample_rate": SR,
            "duration": DURATION,
            "segments": metadata,
        }, f, ensure_ascii=False, indent=2)

    print(f"Saved narration: {narration_wav} (peak={np.max(np.abs(master)):.3f})")
    print(f"Saved voice ref: {voice_ref_wav}")
    print(f"Saved timings:   {meta_path}")


if __name__ == "__main__":
    asyncio.run(main())

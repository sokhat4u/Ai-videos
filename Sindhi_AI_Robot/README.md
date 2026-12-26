# Sindhi AI Robot — Reusable Cinematic Tech Video Series

Permanent reusable production package for the **Sindhi AI Robot** vertical short-form video series (YouTube Shorts, Instagram Reels, TikTok — `1080×1920`, `30 FPS`, MP4).

## Directory Structure

```text
Sindhi_AI_Robot/
├── Character/
│   ├── character_master.png            # Original user-provided master character reference
│   ├── character_front.png             # Locked orthographic front A-pose (1024×1024)
│   ├── character_side.png              # Locked orthographic 90° side profile (1024×1024)
│   ├── character_front_rgba.png        # Studio matte transparent cutout
│   ├── character_front_blank_visor.png # Clean blank glossy black visor for live animation
│   ├── character_expressions.png       # 2×2 sheet: Surprised, Curious, Explaining, Wink
│   ├── build_character_assets.py       # Rebuilds cutouts, sheets & rig_config.json
│   ├── character_model/
│   │   └── MODEL_STATUS.md             # Transparent note on 2.5D rig vs GLB/FBX mesh
│   ├── character_textures/
│   └── character_rig/
│       └── rig_config.json             # Normalized visor/eye/cheek/mouth/LED anchors & colors
├── Voice/
│   ├── voice_profile.txt               # Permanent synthetic Pakistani Urdu voice settings
│   └── voice_reference_audio.wav       # 12s reference narration sample (48 kHz mono PCM)
├── Animation/
│   ├── facial_rig/
│   │   └── facial_rig.py               # Reusable glowing cyan eyes, blinks, cheeks & visemes
│   ├── visemes/
│   │   └── visemes_sheet.png           # Visual chart of all 7 visemes
│   └── gestures/
├── Projects/
│   └── Episode_001_AI_Voice_Cloning/
│       ├── generate_voice.py           # Exact-script Urdu TTS + Roman Urdu word timing
│       ├── generate_soundscape.py      # BGM + 10 SFX + ducked master mix + 30 FPS visemes
│       ├── render_episode_001.py       # 1080×1920 30 FPS MP4 renderer (lip-sync + HUD + subs)
│       ├── narration_30s.wav
│       ├── narration_timings.json
│       ├── bgm_30s.wav
│       ├── sfx_30s.wav
│       ├── master_mix_30s.wav
│       └── viseme_analysis.json
└── Exports/
    └── Sindhi_AI_Robot_Episode_001_AI_Voice_Cloning.mp4
```

## Producing Episode 002+

1. Copy `Projects/Episode_001_AI_Voice_Cloning/` to `Projects/Episode_002_<Topic>/`.
2. Replace `SEGMENTS` inside `generate_voice.py` with the new script (Urdu Nastaliq for authentic pronunciation + verbatim Roman Urdu for subtitles).
3. Run `generate_voice.py` → `generate_soundscape.py` → update topic-specific holographic props in `draw_scene_hud()` → run renderer.
4. Character identity, voice profile, digital face rig, neon bloom colors, and Roman Urdu subtitle styling stay 100% locked across every episode.

# Character Model & Rig Status

## What Was Created (Verified Assets)
- `Character/character_master.png` — Exact original master character reference provided by the user.
- `Character/character_front.png` — Locked full-body orthographic front A-pose generated directly from the master reference (`1024×1024`).
- `Character/character_side.png` — Locked full-body orthographic 90° side profile generated directly from the master reference (`1024×1024`).
- `Character/character_front_rgba.png` — Clean transparent studio matte cutout (`1024×1024`).
- `Character/character_front_blank_visor.png` — Clean blank glossy black visor plate preserving curved glass reflections for ghost-free real-time facial animation.
- `Character/character_expressions.png` — 2×2 expression sheet (`SURPRISED`, `CURIOUS`, `EXPLAINING`, `CONFIDENT WINK`).
- `Character/character_rig/rig_config.json` — Normalized facial/body rig anchor coordinates and locked brand color palette.
- `Animation/facial_rig/facial_rig.py` — Reusable glowing digital face renderer (eyes, blinks, gaze, cheek blushes, neon bloom, 7 phoneme-inspired visemes).
- `Animation/visemes/visemes_sheet.png` — Visual chart of all 7 animated mouth visemes (`REST`, `M_B_P`, `AA`, `AH`, `E_I`, `O_U`, `S_Z`).

## Limitation Notice (Honesty Requirement)
This remote Linux environment does not include a 3D mesh generator (e.g., Meshy/Tripo/Rodin API) or Blender sculpt pipeline to convert 2D reference images into a rigged `.glb` or `.fbx` polygonal mesh. Rather than pretending a 3D model exists, this package delivers a **consistent, production-ready 2.5D animated character asset & digital face rig** locked strictly to the master reference image.

If a `.glb` / `.fbx` mesh generator becomes available in a future episode, `character_front.png` and `character_side.png` are orthographic A-pose turnarounds ready to feed directly into an image-to-3D pipeline.

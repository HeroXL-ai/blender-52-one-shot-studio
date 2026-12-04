# Blender 5.2 LTS — One-Shot Studio Rules & `bpy_templates`

A production-tested studio ruleset and live-verified Python (`bpy`) helper library built for **AI agents** working with **Blender 5.2 LTS**.

> **Built & live-tested in Google Antigravity with Blender 5.2.3 LTS.** *(Not yet tested on Claude Code / Cursor — though everything is plain Markdown + standard Python `bpy`, so community test reports are welcome!)*

---

## Real A/B Proof — Same Model, Same Prompt, Zero Manual Edits

Both scenes below were generated completely from scratch via Python (`bpy`) from the **exact same prompt** (*"Imperial Horological Falcon Automaton"*, zero external 3D models, zero downloaded textures). The **only difference**: Project B received `BLENDER_ONE_SHOT_RULES.md` + `bpy_templates/`.

### Macro Detail Comparison (1080p Cycles GPU, 144 Samples)
![A/B Cycles 1080p Macro Comparison](assets/ab_cycles_macro_1080p.png)

### Wide Establishing Comparison (1080p Cycles GPU, 144 Samples)
![A/B Cycles 1080p Wide Comparison](assets/ab_cycles_wide_1080p.png)

---

## Why This Exists

Distilled from **57 verified post-2019 human Blender artist tutorials & Blender Conference (BCON) talks** across 31 channels (zero AI-slop tutorials; full creator credits in [`SOURCES.md`](SOURCES.md)) and live-verified headless against **Blender 5.2.3 LTS** (`0` errors, `0` DeprecationWarnings).

Out of the box, AI-generated Blender scripts almost always fall into the same **"cheap CGI" traps**:
- Default grey World (`Strength = 1.0`) washing out shadows and reflections
- Razor-sharp 90° edges with no bevels or weighted normals
- Constant `Roughness = 0.3` plastic shaders
- Deprecated Blender 3.x/4.x Python APIs that crash immediately in **Blender 5.2 LTS** (`ShaderNodeTexMusgrave`, `scene.node_tree`, `action.fcurves`, `use_auto_smooth`, `CompositorNodeComposite`, etc.)

Drop `BLENDER_ONE_SHOT_RULES.md` + `bpy_templates/` into your project folder and tell your agent:

> *"Read `BLENDER_ONE_SHOT_RULES.md` first and use the Blender 5.2 helpers in `bpy_templates/`."*

---

## What's Included

```text
blender-52-one-shot-studio/
├── BLENDER_ONE_SHOT_RULES.md   # Compact 156-line studio ruleset + Blender 5.2 API migration table
├── SOURCES.md                  # Full attribution & links to all 57 verified human Blender videos (31 channels)
├── bpy_templates/              # 7 live-verified Blender 5.2.3 LTS Python modules
│   ├── __init__.py
│   ├── setup_cycles_cinematic.py         # GPU Cycles, AgX, Adaptive Sampling, OIDN, Motion Blur
│   ├── setup_compositor_filmlook.py      # Native Blender 5.2 CompositorNodeTree + ASC-CDL + subtle Glare/Grain
│   ├── lighting_studio_and_volumetrics.py# World=0, Kelvin 3-point/reverse-key, Gobos, local volume domains
│   ├── material_imperfections_helper.py  # Binary Metallic, Multi-Scale Noise Roughness, Bump, AO grime
│   ├── camera_cinematic_rig.py           # Full-frame rig, focus Empty, Slotted Actions, Cam_Pivot shake
│   └── geometry_quality_helper.py        # Bevel (MITER_ARC) + WeightedNormal + studio cyclorama + warbles
├── LICENSE                     # MIT
└── README.md
```

---

## Quick Python Example (Blender 5.2.3 LTS)

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))

from bpy_templates import (
    apply_cycles_cinematic,
    apply_compositor_filmlook,
    clear_default_world_gray,
    create_studio_three_point_rig,
    create_brushed_metal,
    create_cinematic_camera_rig,
    add_studio_backdrop_cyc,
    prepare_studio_mesh,
)

# 1. Cycles GPU + AgX + Native 5.2 Compositor
apply_cycles_cinematic(preset="production", resolution=(1920, 1080), fps=24, look="AgX - Medium High Contrast")
apply_compositor_filmlook(glare_strength=0.14, lens_dispersion=0.003, vignette_strength=0.18, grain_strength=0.010)

# 2. Kill Default World Grey + Studio Kelvin Lighting
clear_default_world_gray(strength=0.0)
create_studio_three_point_rig(target_location=(0, 0, 0.5), key_temp=4400.0, fill_temp=7600.0, add_negative_fill=True)
add_studio_backdrop_cyc(width=8.0, depth=8.0, height=4.0)

# 3. Camera Rig (85mm Hero Product Lens)
rig = create_cinematic_camera_rig(location=(0, -3.5, 1.2), target_location=(0, 0, 0.5), lens=85.0, fstop=5.6)
```

---

## Key Blender 5.2 LTS Breaking Changes Handled Automatically

- **Compositor:** Uses `scene.compositing_node_group` (`CompositorNodeTree`) + `NodeGroupOutput` (instead of removed `scene.node_tree` / `CompositorNodeComposite`)
- **Mix Nodes:** Uses `ShaderNodeMix` (`data_type='RGBA'`, color inputs `6`/`7`, output `2`) instead of removed `MixRGB`
- **Procedural Noise:** Uses `ShaderNodeTexNoise` (`noise_type='MULTIFRACTAL'`, `normalize=False`) instead of removed `ShaderNodeTexMusgrave`
- **Slotted Actions:** Uses `action.layers[0].strips[0].channelbags[0].fcurves` via `get_action_fcurves()` instead of removed `action.fcurves`
- **EEVEE & Smoothing:** Uses `'BLENDER_EEVEE'` and `shade_smooth_by_angle` instead of removed `'BLENDER_EEVEE_NEXT'` / `mesh.use_auto_smooth`

---

## Credits & Attribution

All techniques are distilled from real human Blender educators and official Blender Conference (BCON) talks. See [`SOURCES.md`](SOURCES.md) for the complete credited list of all 57 videos and 31 creators (no raw transcripts are redistributed).

## License

MIT License — see [`LICENSE`](LICENSE).

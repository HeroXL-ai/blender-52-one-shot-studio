# BLENDER ONE-SHOT STUDIO RULES (Blender 5.2 LTS — Deutsch & `bpy`)

> **Zweck:** Kompaktes, verbindliches Produktions-Regelwerk für **jedes** künftige Blender-Projekt (Fotorealistisches Still, Produkt-Visualisierung, Architektur, 3D-Szene oder animiertes Video). Verhindert den „Billig-CGI-Look“ systematisch bereits im ersten Durchlauf.
> **Ziel-Engine:** **Blender 5.2.3 LTS** (deutsche UI `Deutsch` + verifizierte native `bpy`-APIs) · **Wissensbasis:** 57 ausgewertete Experten-Videos (`SOURCES.md`), 5 Deep-Dive-Playbooks (`kb/01..05_*.md`), live-getestete Module (`bpy_templates/`).

---

## 1. Verbindliche One-Shot-Pipeline (Exakte Reihenfolge)

1. **Maßstab & Szene (`1:1` Meter):** Alle Objekte in realen Metern modellieren; danach **immer** *Objektmodus → `Strg+A` → Skalierung* (`transform_apply(scale=True)`).
2. **Geometrie-Qualität vor Material:** Jede sichtbare harte Kante bekommt eine **Fase (Bevel)** (`0.5–5 mm`, `2–3` Segmente, `miter_outer='MITER_ARC'`) + *Nach Winkel glatt schattieren* (`shade_smooth_by_angle`) + **`Weighted Normal`-Modifikator** am Stack-Ende (`use_pin_to_last=True`).
3. **Kamera ZUERST setzen & sperren:** Brennweite (`35 mm` Kino / `50 mm` Standard / **`85–135 mm` Produkt & Hero**), Sensor `36.0 mm`, Fokus-Empty (`focus_object`), realistischer F-Stop (`f/2.0–f/5.6`), Passepartout `0.90`, Drittel-Regel aktivieren. **Erst danach beleuchten!**
4. **Welt-Grau töten & Licht-Hierarchie aufbauen:** Standard-Welt-Hintergrundstärke auf **`0.0`** setzen. Dann isoliert in fester Reihenfolge beleuchten: **1) Dominantes Key Light** (oft **Reverse Key** 110°–150° hinter/neben Motiv), **2) subtiles Fill / Negative Fill**, **3) Rim / Kicker** zur Silhouetten-Trennung, **4) optionale Gobos / lokale Volume-Domain**. Belichtung mit *Falschfarben (False Color)* prüfen (Mitteltöne ≈ Grau).
5. **Physikalische PBR-Materialien + Imperfections:** Albedo-Korridor `0.03–0.85`, `Metallic` binär (`0.0` oder `1.0`), **niemals** konstante `Roughness` (immer Multi-Scale `Noise` → `Map Range`), feiner `Bump` (`Distance 0.001–0.005 m`, `Strength 0.05–0.25`), `Ambient Occlusion`-Ritzenschmutz (`Distance 0.1–0.25 m`).
6. **Cycles + AgX + Compositor 5.2 aktivieren:** GPU-Only Cycles, Adaptive Sampling `0.03`, OpenImageDenoise (`RGB_ALBEDO_NORMAL`, `ACCURATE`, `HIGH`), Farbmanagement **`AgX`** (`AgX - Medium High Contrast` oder `AgX - Punchy`), subtiler Compositor-Filmlook (Fog Glow/Bloom, minimale Lens Dispersion, sanfte Vignette, dezenter Film Grain).
7. **Animation & Export-Disziplin:** Keine linearen Knicke bei Einzel-Shots (weiche Bezier-S-Kurven; `LINEAR` nur für nahtlose Montage-Schnitte), subtiler desynchronisierter Kamera-`Noise`-Modifier, `Motion Blur` (`Shutter 0.5`, `'CENTER'`), animierter Cycles-Seed (`use_animated_seed=True`). Lange Animationen **immer erst als 16-Bit PNG- oder OpenEXR-Sequenz** rendern, danach per VSE/FFmpeg zu MP4 (H.264 `PERC_LOSSLESS`) encodieren!

---

## 2. Harte Regeln: STRIKT VERBOTEN vs. IMMER MACHEN

| # | ❌ STRIKT VERBOTEN (Cheap-CGI-Killer) | ✅ IMMER MACHEN (Studio-Standard) |
|---:|---|---|
| **1** | **Messerscharfe 90°-Kanten** ohne Bevel | Jede Kante abfasen (`BEVEL`: `0.0005–0.005 m`, `2–3` Seg., `MITER_ARC`) + `WEIGHTED_NORMAL` |
| **2** | **Nicht angewendete Skalierung** (`scale != (1,1,1)`) | Vor Bevel, Shader, Physik & GeoNodes immer `Strg+A → Skalierung` anwenden |
| **3** | **Standard-Weltgrau (`Strength=1.0`, grau)** laufen lassen | Welt auf `Strength = 0.0` töten; oder HDRI per `Light Path [Is Camera Ray]` vom Hintergrund trennen |
| **4** | **Flaches Frontlicht / alle Lampen gleich hell** | Klare Licht-Hierarchie (Key:Fill ≈ `4:1–8:1`), Reverse Key bevorzugen, Warm-Key (`4200–4800 K`) vs. Cool-Fill (`7000–8500 K`) |
| **5** | **Welt-Volume (`World Volume`)** über unendliche Szene | Lokale **Volume-Cube-Domain** (`display_type='BOUNDS'`, `Density 0.005–0.03`, `Anisotropy 0.5–0.7`) nutzen |
| **6** | **Reines Schwarz (`0.0`) oder Reinweiß (`1.0`) als Albedo** | Dielektrika strikt im Bereich **`0.03–0.85`** halten (erhält Kontrast, Schatten & Energie-Erhaltung) |
| **7** | **Konstante `Roughness`** (z. B. fix `0.3` → Plastik!) | Immer 2-stufiges `Noise` (Makro + Mikro) → `Map Range` in `Roughness` + subtiler `Bump` |
| **8** | **Bildtexturen (Roughness/Normal/Bump) als `sRGB`** | **`Non-Color` (*Nicht-Farbe*)** für alle Daten-Maps; `sRGB` ausschließlich für `Base Color` & `Emission` |
| **9** | **Standard-`Filmic` / `Standard` View Transform** | Immer **`AgX`** (+ `AgX - Medium High Contrast` oder `AgX - Punchy`) als Standard-Farbmanagement |
| **10** | **Unrealistisches Miniatur-DoF (`f/0.1–f/0.6`)** | Echte Blenden (`f/1.8–f/2.8` Portrait/Makro, `f/4.0–f/5.6` Produkt, `f/8–f/11` Architektur) + Fokus-Empty |
| **11** | **Standard-Brennweite (`50 mm`) blind für alles / zu nah** | Bewusste Objektive: `85–135 mm` für Produkt/Hero, `35 mm` für Kino-Szene, `24–28 mm` (+ `shift_y`) für Architektur |
| **12** | **Roboterhafte Kamera-Knicke & fehlender Motion Blur** | `DAMPED_TRACK` auf Ziel-Empty, saubere Easing-Kurven, subtiler `Noise`-Shake (getrennte Phasen!), `Motion Blur = 0.5` |
| **13** | **Überzogener Compositor** (Neon-Bloom, Regenbogen-CA) | Subtilität: Glare `Strength 0.10–0.25`, Dispersion `0.002–0.008`, Vignette `0.15–0.25`, Grain `0.01–0.02` |
| **14** | **CPU+GPU-Mischbetrieb in Cycles / Default 4096 Samples** | Reiner GPU-Modus (`OPTIX`/`ONEAPI`/`HIP`/`METAL`), Adaptive Sampling `0.03`, `256–512` Samples, OIDN `ACCURATE` |
| **15** | **Lange Animationen direkt als MP4 aus Cycles rendern** | Immer Bildsequenz (**OpenEXR 16-Bit DWAA** oder **PNG 16-Bit**, Kompression `0 %` für max. Speed / `15 %` ausgewogen) → danach VSE/FFmpeg-Export |

---

## 3. Verbindliche Studio-Defaults (Zahlenwerte & Presets)

### 3.1 Cycles & Farbmanagement (*Render-Eigenschaften*)
| Parameter (`bpy`) | Draft / Look-Dev | **Production (Standard)** | Hero (Still / Glas) |
|---|---|---|---|
| `cycles.samples` | `64` | **`256`** (Anim `128–256`) | `512–1024` |
| `cycles.adaptive_threshold` | `0.05` | **`0.03`** | `0.015` |
| `cycles.denoiser` / `input_passes` | `OPENIMAGEDENOISE` / `RGB_ALBEDO_NORMAL` | **`OPENIMAGEDENOISE` / `RGB_ALBEDO_NORMAL`** | `OPENIMAGEDENOISE` / `RGB_ALBEDO_NORMAL` |
| `cycles.denoising_prefilter` / `quality` | `FAST` / `BALANCED` | **`ACCURATE` / `HIGH`** | `ACCURATE` / `HIGH` |
| `max` / `diff` / `glossy` / `transm` / `vol` / `transp` | `6/3/3/6/0/8` | **`8 / 4 / 4 / 8 / 0 / 12`** | `12 / 5 / 6 / 12 / 1 / 16` |
| `sample_clamp_direct` / `sample_clamp_indirect` | `0.0` / `5.0` | **`0.0` / `10.0`** | `0.0` / `10.0` |
| `caustics_reflective` / `_refractive` | `False` / `False` | **`False` / `False`** | `False` (nur Glas-Hero `True`) |
| `blur_glossy` / `use_light_tree` / `use_animated_seed` | `1.0` / `True` / `True` | **`1.0` / `True` / `True`** | `1.0` / `True` / `True` |
| `view_transform` / `look` | `AgX` / `AgX - Medium High Contrast` | **`AgX` / `AgX - Medium High Contrast`** (oder `AgX - Punchy`) | `AgX` / nach Look |
| `use_motion_blur` / `shutter` / `position` | `False` | **`True` / `0.5` / `'CENTER'`** (24 fps Kino) | `True` / `0.5` / `'CENTER'` |

### 3.2 Compositor 5.2 Film-Look (Reihenfolge in Scene-Linear Space)
`Render Layers` → `Glare` (`Type='Fog Glow'`, `Quality='High'`, `Threshold=1.2`, `Strength=0.18`, `Size=0.65`) → `Lens Distortion` (`Distortion=0.008`, `Dispersion=0.004`, `Fit=True`) → `Color Balance` (`Offset/Power/Slope` ASC-CDL für sauberes Linear-HDR-Grading oder `Lift/Gamma/Gain`, nur dezente Feinkorrektur!) → `Vignette` (`Ellipse Mask` + `Gaussian Blur` + `ShaderNodeMix MULTIPLY`, `Factor=0.20`) → `Film Grain` (4D `ShaderNodeTexNoise` mit `#frame`-Treiber + `ShaderNodeMix OVERLAY`, `Factor=0.015`) → **`NodeGroupOutput`**.

### 3.3 Licht, Kelvin & Atmosphäre
- **Welt:** `Background.Strength = 0.0` (oder HDRI via `Light Path [Is Camera Ray]` vom sichtbaren dunklen Hintergrund entkoppeln).
- **Softbox Area Lights:** `shape='RECTANGLE'/'DISK'`, `spread = 30°–65°` (Studio-Grid) bzw. `1°–15°` (dramatische Lichtstreifen ohne Spill).
- **Native Kelvin-Temperaturen (Blender 5.2 `light.use_temperature = True`):**
  - Kerze/Feuer: `1700–1900 K` · Glühbirne: `2700 K` · Golden Hour / Warm-Key: `3800–4800 K` · Tageslicht: `5600–6500 K` · Kühles Fill/Skylight: `7000–9000 K`.
- **Volumetrics:** Lokaler Cube (`display_type='BOUNDS'`, `visible_shadow=False`), `Principled Volume`: `Density = 0.008–0.025`, `Anisotropy = 0.55–0.70`, 3D-`Noise` für Wolkigkeit; `cycles.volume_step_rate = 0.5` bei 3D-Noise-Nebel (`1.0–1.5` bei homogenem Nebel), `volume_max_steps = 128–256`, `volume_bounces = 0` (Hero: `1`). Fill-/Fake-GI-Lampen: `obj.visible_volume_scatter = False`!

### 3.4 PBR-Richtwerte (Principled BSDF 5.2)
- **Gebürstetes Metall:** `Metallic=1.0`, `Base Color` `#8A8A8A–#CFCFCF`, `Roughness` `0.15–0.35` (gestrecktes Noise), `Anisotropic=0.3–0.6`, optional `Bevel`+`Geometry(Normal)` Edge Wear.
- **Autolack / Lackiertes Metall:** `Metallic=0.85–1.0` (Metallic-Lack) bzw. `0.0` (Uni), `Coat Weight=1.0`, `Coat Roughness=0.03–0.08`, `Coat IOR=1.5`.
- **Mattes Industriekunststoff / Gummi:** `Metallic=0.0`, `IOR=1.48–1.52`, `Roughness` `0.35–0.60`, Mikro-Noise-Bump (`Distance=0.001`).
- **Beton / Stein:** `Metallic=0.0`, `Diffuse Roughness=0.4–0.6`, `Specular IOR Level=0.35`, `Roughness` `0.50–0.85`, Multi-Scale Noise + Voronoi + `AO`-Ritzenschmutz.
- **Glas:** `Transmission Weight=1.0`, `IOR=1.50–1.52`, `Roughness` `0.01–0.04`; bei dünnen Fensterscheiben `Thin Wall=True` + `obj.visible_shadow=False` (verhindert dunkle Innenräume & Fireflies!).
- **Staub-Effekt auf jeder Oberfläche:** `Sheen Weight=0.10–0.25`, `Sheen Roughness=0.6–0.8` oder `Geometry(Normal).Z` Maske.

### 3.5 Kamera, Bewegung & Geometrie
- **Brennweiten (`lens`, Sensor `36 mm`):** `85–135 mm` Produkt/Portrait · `50 mm` Natürlich · `35 mm` Kino · `24–28 mm` Architektur (waagerecht + `shift_y` gegen stürzende Linien!).
- **Blende (`dof`):** `aperture_blades = 7`, `aperture_ratio = 1.0` (oder `1.33–1.6` anamorph), `focus_object = FP_Fokus`-Empty.
- **Camera Shake (`FModifierNoise`, `blend_type='ADD'`, getrennte `phase` pro X/Y/Z!):**
  - *Stativ / Atmen:* `strength = 0.003–0.006 rad`, `scale = 35–50`.
  - *Handheld:* `strength = 0.015–0.025 rad`, `scale = 14–22`.
- **Geometrie:** `Bevel` (`0.0005–0.005 m`, `2–3` Seg., `ANGLE 30°`, `MITER_ARC`, `harden_normals=False`) → `Weighted Normal` (`FACE_AREA`, `weight=50`, `keep_sharp=False`, `use_pin_to_last=True`). Große Flächen (Wände, Glas, Props) mit subtilen „Warbles“ (großskaliges Noise in `Bump` oder sanfter `Displace`) brechen.

---

## 4. KRITISCHE Blender 5.2 LTS API-Regeln (Breaking Changes!)

> Alle Punkte wurden direkt gegen **Blender 5.2.3 LTS** live verifiziert. **Niemals** veraltete 3.x/4.x-Muster schreiben!

| ❌ Veraltet / Entfernt (CRASH in 5.2!) | ✅ Korrekte Blender 5.2.3 LTS API |
|---|---|
| `scene.node_tree` / `scene.use_nodes = True` | `ng = bpy.data.node_groups.new("Comp", "CompositorNodeTree"); scene.compositing_node_group = ng` |
| `CompositorNodeComposite` | `ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')` + `NodeGroupOutput` |
| `CompositorNodeMixRGB` / `ShaderNodeMixRGB` | `ShaderNodeMix` mit `data_type='RGBA'` (**Achtung:** Color-Inputs sind Index `6`/`7`, Output ist Index `2`!) |
| `CompositorNodeTexture` | `ShaderNodeTexNoise` direkt im Compositor-Tree nutzen |
| `glare.glare_type = ...` / `lens.use_fit = ...` | Parameter sind in 5.2 **Input-Sockets**: `glare.inputs["Type"].default_value = "Fog Glow"`, `lens.inputs["Fit"].default_value = True` |
| `ShaderNodeTexMusgrave` | **Entfernt!** → `ShaderNodeTexNoise` mit `noise_type='MULTIFRACTAL'` und `normalize=False` |
| `action.fcurves` | **Entfernt (Slotted Actions)!** → `action.layers[0].strips[0].channelbags[0].fcurves` (Helper: `get_action_fcurves()`) |
| `mesh.use_auto_smooth = True` | **Entfernt!** → `bpy.ops.object.shade_smooth_by_angle(angle=...)` oder `shade_auto_smooth()` |
| `scene.render.engine = 'BLENDER_EEVEE_NEXT'` | Zurückbenannt zu `'BLENDER_EEVEE'` (Realismus-Standard bleibt `'CYCLES'`) |
| `sky.sky_type = 'NISHITA'` | In 5.2 ersetzt durch `'SINGLE_SCATTERING'` oder `'MULTIPLE_SCATTERING'` |
| `mat.use_nodes = True` (unbedingt) | Wirft DeprecationWarning (6.0) → nur wenn `mat.node_tree is None` setzen (Helper: `ensure_node_tree()`) |
| `image_settings.file_format = 'FFMPEG'` allein | In 5.2 zuerst `image_settings.media_type = 'VIDEO'`, dann `file_format = 'FFMPEG'` |
| `Principled BSDF` alte Socket-Namen | Exakt: `Specular IOR Level`, `Subsurface Weight`, `Transmission Weight`, `Coat Weight`, `Thin Wall` |
| `AreaLight.is_portal` / `use_multiple_importance_sampling` | Existieren in 5.2 nicht mehr; stattdessen `light.use_temperature = True` & `light.temperature` nativ nutzen! |

---

## 5. One-Shot Python Quickstart (`bpy_templates/`)

Bei **jedem** neuen Blender-5.2-Skript oder MCP-Auftrag direkt die live-verifizierten Module aus `bpy_templates/` importieren statt fehleranfällige Defaults neu zu schreiben:

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))  # Workspace-Root in sys.path

from bpy_templates import (
    apply_cycles_cinematic, configure_output_format, apply_compositor_filmlook,
    clear_default_world_gray, setup_hdri_separated, create_studio_three_point_rig,
    create_gobo_spotlight, create_volumetric_fog_domain,
    create_brushed_metal, create_painted_metal_carpaint, create_matte_industrial_plastic,
    create_realistic_concrete, create_procedural_wood, create_architectural_glass,
    create_cinematic_camera_rig, animate_camera_move, add_subtle_camera_shake,
    prepare_studio_mesh, add_studio_backdrop_cyc, add_subtle_warble,
)

# 1) Render, AgX & Compositor 5.2 Film-Look
apply_cycles_cinematic(preset="production", resolution=(1920, 1080), fps=24, look="AgX - Medium High Contrast")
configure_output_format(mode="exr_sequence", filepath="//renders/shot_01_")
apply_compositor_filmlook(glare_strength=0.18, lens_dispersion=0.004, vignette_strength=0.20, grain_strength=0.015)

# 2) Welt töten + Studio-Licht + optionaler Nebel
clear_default_world_gray(strength=0.0)
create_studio_three_point_rig(target_location=(0, 0, 0.5), key_temp=4500.0, fill_temp=7200.0, add_negative_fill=True)
add_studio_backdrop_cyc(width=8.0, depth=8.0, height=4.0)

# 3) Geometrie-Qualität + PBR-Material + Kamera-Rig
# prepare_studio_mesh(hero_obj, bevel_width=0.002, bevel_segments=3)
# hero_obj.data.materials.append(create_brushed_metal("Hero_Metal"))
rig = create_cinematic_camera_rig(location=(0, -3.5, 1.2), target_location=(0, 0, 0.5), lens=85.0, fstop=3.2)
animate_camera_move(rig["camera"], (0.0, -3.5, 1.2), (0.6, -3.1, 1.3), frame_start=1, frame_end=120)
add_subtle_camera_shake(rig["camera"], preset="tripod_breath")
```

---

## 6. Deutsche Blender-5.2-UI-Regel & Deep-Dive Index

- **UI-Sprache:** Bei jeder Erklärung für den Nutzer **immer deutsche Blender-5.2-UI-Begriffe** nennen (z. B. *Render-Eigenschaften → Farbmanagement → Ansichts-Transformation: AgX*, *Objektmodus / Bearbeitungsmodus*, *Modifikatoren → Generieren → Fase (Bevel)*, *Materialvorschau*, *Seitenleiste (Taste N)*) — bei Code zusätzlich exakte englische `bpy`-Bezeichner.
- **Nachschlage-Playbooks für Spezialfälle:**
  - `kb/01_render_color_compositing.md` — Cycles-Optimierung, AgX-Hue-Skewing/Raw-Workflow, Compositor 5.2, EXR/VSE/FFmpeg.
  - `kb/02_lighting_and_atmosphere.md` — Reverse Key, Softbox-Spread, Gobos, HDRI-Dome, lokale Volume-Domains & Holdout-Compositing.
  - `kb/03_materials_and_imperfections.md` — Principled BSDF 5.2 (32 Sockets), Multi-Scale Imperfections, Edge Wear, AO Dirt & 5 Rezept-Ketten.
  - `kb/04_camera_animation_video.md` — Vollformat/Super-35, Fokus-Empty, 5-Punkt-Rig, FPV-Physik-Rig, Slotted Actions, Motion Blur & Lens-Optik.
  - `kb/05_modeling_geonodes_experiments.md` — Bevel-Troubleshooting, Weighted Normals, Warbles, GeoNodes-Architektur, Proximity, Trails, 5.2-Physik-Nodes & Zerstörung.

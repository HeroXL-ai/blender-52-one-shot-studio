"""Cycles Cinematic Render & Output Setup for Blender 5.2.3 LTS.

Studio defaults derived from Playbook 01 (Rendering, Farbmanagement & Export).
Implements AgX color management, GPU-only Cycles acceleration with safe CPU
fallback, OpenImageDenoise (RGB_ALBEDO_NORMAL / ACCURATE / HIGH), Adaptive
Sampling, clean Light Paths, 180-degree shutter Motion Blur, and Blender 5.2
native output configuration (including ``image_settings.media_type``).

Deutsche Blender-5.2-UI-Pfade:
    - Render-Eigenschaften -> Render-Engine: Cycles / Gerät: GPU-Berechnung
    - Render-Eigenschaften -> Sampling -> Render -> Rauschschwellwert / Entrauschen
    - Render-Eigenschaften -> Lichtpfade -> Maximale Rückprallzahl / Klemmen
    - Render-Eigenschaften -> Farbmanagement -> Ansichts-Transformation: AgX
    - Ausgabe-Eigenschaften -> Format / Ausgabe -> Medientyp (Bild / Video)
"""

from __future__ import annotations

from typing import Any

import bpy

CYCLES_PRESETS: dict[str, dict[str, Any]] = {
    "draft": {
        "samples": 64,
        "adaptive_threshold": 0.05,
        "adaptive_min_samples": 16,
        "max_bounces": 6,
        "diffuse_bounces": 3,
        "glossy_bounces": 3,
        "transmission_bounces": 6,
        "volume_bounces": 0,
        "transparent_max_bounces": 8,
        "use_fast_gi": True,
        "ao_bounces_render": 2,
        "denoising_prefilter": "FAST",
        "denoising_quality": "BALANCED",
    },
    "production": {
        "samples": 256,
        "adaptive_threshold": 0.03,
        "adaptive_min_samples": 32,
        "max_bounces": 8,
        "diffuse_bounces": 4,
        "glossy_bounces": 4,
        "transmission_bounces": 8,
        "volume_bounces": 0,
        "transparent_max_bounces": 12,
        "use_fast_gi": False,
        "ao_bounces_render": 2,
        "denoising_prefilter": "ACCURATE",
        "denoising_quality": "HIGH",
    },
    "hero": {
        "samples": 512,
        "adaptive_threshold": 0.015,
        "adaptive_min_samples": 64,
        "max_bounces": 12,
        "diffuse_bounces": 5,
        "glossy_bounces": 6,
        "transmission_bounces": 12,
        "volume_bounces": 1,
        "transparent_max_bounces": 16,
        "use_fast_gi": False,
        "ao_bounces_render": 2,
        "denoising_prefilter": "ACCURATE",
        "denoising_quality": "HIGH",
    },
}

_GPU_BACKEND_PRIORITY: tuple[str, ...] = ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL")


def _configure_cycles_device(scene: bpy.types.Scene, prefer_gpu: bool = True) -> tuple[str, str]:
    """Safely configure Cycles GPU-only acceleration with clean CPU fallback.

    Follows the studio GPU-only rule (never mix CPU + GPU, which slows down
    final buckets). Safe in headless/CI environments without GPU drivers.

    Returns:
        Tuple of ``(device_mode, backend_name)`` such as ``('GPU', 'OPTIX')``
        or ``('CPU', 'NONE')``.
    """
    if not prefer_gpu:
        scene.cycles.device = "CPU"
        scene.cycles.denoising_use_gpu = False
        scene.render.compositor_device = "CPU"
        return ("CPU", "NONE")

    try:
        cycles_addon = bpy.context.preferences.addons.get("cycles")
        if cycles_addon is None:
            raise RuntimeError("Cycles addon preferences unavailable")

        cprefs = cycles_addon.preferences
        available_types: set[str] = set()
        if hasattr(cprefs, "get_device_types"):
            for item in cprefs.get_device_types(bpy.context):
                if item and len(item) > 0:
                    available_types.add(item[0])

        for backend in _GPU_BACKEND_PRIORITY:
            if available_types and backend not in available_types:
                continue
            try:
                cprefs.compute_device_type = backend
                cprefs.refresh_devices()
            except Exception:
                continue

            gpu_devices = [d for d in cprefs.devices if d.type == backend]
            if gpu_devices:
                # Strict GPU-only rule: enable GPU devices, disable CPU.
                for dev in cprefs.devices:
                    dev.use = dev.type == backend
                scene.cycles.device = "GPU"
                scene.cycles.denoising_use_gpu = True
                scene.render.compositor_device = "GPU"
                return ("GPU", backend)
    except Exception:
        pass

    scene.cycles.device = "CPU"
    scene.cycles.denoising_use_gpu = False
    scene.render.compositor_device = "CPU"
    return ("CPU", "NONE")


def apply_cycles_cinematic(
    scene: bpy.types.Scene | None = None,
    preset: str = "production",
    prefer_gpu: bool = True,
    resolution: tuple[int, int] = (1920, 1080),
    fps: int = 24,
    view_transform: str = "AgX",
    look: str = "AgX - Medium High Contrast",
    exposure: float = 0.0,
    motion_blur: bool = True,
    shutter: float = 0.5,
    animated_seed: bool = True,
    persistent_data: bool = True,
) -> dict[str, Any]:
    """Configure a Blender 5.2 scene for cinematic Cycles rendering.

    Args:
        scene: Target scene. Defaults to ``bpy.context.scene``.
        preset: Quality tier: ``'draft'``, ``'production'``, or ``'hero'``.
        prefer_gpu: Try GPU-only Cycles acceleration with safe CPU fallback.
        resolution: Output ``(width, height)`` in pixels.
        fps: Frame rate (24 for cinema, 30 for product/social).
        view_transform: Color management view transform (``'AgX'`` or ``'ACES 2.0'``).
        look: Color management look (e.g. ``'AgX - Medium High Contrast'``, ``'AgX - Punchy'``).
        exposure: Color management exposure offset in EV.
        motion_blur: Enable raytraced Motion Blur (180-degree rule).
        shutter: Motion blur shutter fraction (``0.5`` = 180 deg, ``0.25`` = 90 deg action).
        animated_seed: Animate Cycles noise seed per frame to avoid static screen grain.
        persistent_data: Keep BVH and shader data resident across animation frames.

    Returns:
        Dictionary summarizing the applied Cycles configuration.
    """
    scene = scene or bpy.context.scene
    preset_key = preset.lower()
    if preset_key not in CYCLES_PRESETS:
        raise ValueError(f"Unknown preset '{preset}'. Expected one of: {tuple(CYCLES_PRESETS)}")

    cfg = CYCLES_PRESETS[preset_key]
    scene.render.engine = "CYCLES"
    c = scene.cycles
    r = scene.render

    device_mode, backend = _configure_cycles_device(scene, prefer_gpu=prefer_gpu)

    # Resolution & frame rate
    r.resolution_x = int(resolution[0])
    r.resolution_y = int(resolution[1])
    r.resolution_percentage = 100
    r.fps = int(fps)
    r.fps_base = 1.0

    # Sampling & OpenImageDenoise
    c.use_adaptive_sampling = True
    c.samples = cfg["samples"]
    c.adaptive_threshold = cfg["adaptive_threshold"]
    c.adaptive_min_samples = cfg["adaptive_min_samples"]
    c.use_animated_seed = bool(animated_seed)

    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    c.denoising_prefilter = cfg["denoising_prefilter"]
    c.denoising_quality = cfg["denoising_quality"]

    # Light paths & anti-firefly clamping
    c.max_bounces = cfg["max_bounces"]
    c.diffuse_bounces = cfg["diffuse_bounces"]
    c.glossy_bounces = cfg["glossy_bounces"]
    c.transmission_bounces = cfg["transmission_bounces"]
    c.volume_bounces = cfg["volume_bounces"]
    c.transparent_max_bounces = cfg["transparent_max_bounces"]

    c.sample_clamp_direct = 0.0  # Preserve HDR highlights for AgX & Glare
    c.sample_clamp_indirect = 10.0  # Suppress indirect bounce fireflies
    c.blur_glossy = 1.0
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.use_light_tree = True

    c.use_fast_gi = cfg["use_fast_gi"]
    c.ao_bounces_render = cfg["ao_bounces_render"]

    # Performance & Motion Blur
    r.use_persistent_data = bool(persistent_data)
    r.use_motion_blur = bool(motion_blur)
    r.motion_blur_shutter = float(shutter)
    r.motion_blur_position = "CENTER"

    # Color Management (Farbmanagement)
    scene.display_settings.display_device = "sRGB"
    scene.view_settings.view_transform = view_transform
    scene.view_settings.look = look
    scene.view_settings.exposure = float(exposure)
    scene.view_settings.gamma = 1.0

    return {
        "preset": preset_key,
        "engine": scene.render.engine,
        "device": device_mode,
        "backend": backend,
        "samples": c.samples,
        "adaptive_threshold": c.adaptive_threshold,
        "resolution": (r.resolution_x, r.resolution_y),
        "fps": r.fps,
        "view_transform": scene.view_settings.view_transform,
        "look": scene.view_settings.look,
    }


def configure_output_format(
    scene: bpy.types.Scene | None = None,
    mode: str = "exr_sequence",
    filepath: str = "//renders/frame_",
    from_sequencer: bool = True,
    from_baked_png: bool = False,
) -> dict[str, Any]:
    """Configure Blender 5.2 render output format safely.

    Uses Blender 5.2's explicit ``image_settings.media_type`` API (``'IMAGE'``
    vs ``'VIDEO'``). Always render long Cycles animations to image sequences
    first, then encode to video in the VSE.

    Args:
        scene: Target scene. Defaults to ``bpy.context.scene``.
        mode: One of ``'png_sequence'``, ``'exr_sequence'``, ``'mp4_h264'``,
            or ``'prores_422'``.
        filepath: Relative or blend-relative output path (e.g. ``'//renders/frame_'``).
        from_sequencer: For video modes, enable VSE and disable ``use_compositing``
            to prevent accidental double-compositing when encoding EXR or PNG sequences.
        from_baked_png: When encoding video from already AgX-baked PNGs in the
            VSE, set ``True`` to switch ``view_transform = 'Standard'`` so AgX
            is not applied twice.

    Returns:
        Dictionary describing the configured output settings.
    """
    scene = scene or bpy.context.scene
    r = scene.render
    img = r.image_settings
    mode_key = mode.lower()

    r.filepath = filepath
    r.use_overwrite = True

    if mode_key == "png_sequence":
        img.media_type = "IMAGE"
        img.file_format = "PNG"
        img.color_mode = "RGBA"
        img.color_depth = "16"
        img.compression = 15
        r.use_compositing = True
        r.use_sequencer = False
    elif mode_key == "exr_sequence":
        img.media_type = "IMAGE"
        img.file_format = "OPEN_EXR"
        img.color_mode = "RGBA"
        img.color_depth = "16"  # 16-bit Half Float
        img.exr_codec = "DWAA"
        r.use_compositing = True
        r.use_sequencer = False
    elif mode_key == "mp4_h264":
        img.media_type = "VIDEO"  # Blender 5.2 sets file_format = 'FFMPEG'
        img.color_mode = "RGB"
        r.ffmpeg.format = "MPEG4"
        r.ffmpeg.codec = "H264"
        r.ffmpeg.constant_rate_factor = "PERC_LOSSLESS"
        r.ffmpeg.ffmpeg_preset = "BEST"
        r.ffmpeg.audio_codec = "AAC"
        if from_sequencer or from_baked_png:
            r.use_sequencer = True
            r.use_compositing = False
        if from_baked_png:
            scene.view_settings.view_transform = "Standard"
            scene.view_settings.look = "None"
            scene.view_settings.exposure = 0.0
    elif mode_key == "prores_422":
        img.media_type = "VIDEO"
        img.color_mode = "RGB"
        r.ffmpeg.format = "QUICKTIME"
        r.ffmpeg.codec = "PRORES"
        r.ffmpeg.constant_rate_factor = "PERC_LOSSLESS"
        r.ffmpeg.ffmpeg_preset = "BEST"
        r.ffmpeg.audio_codec = "PCM"
        if from_sequencer or from_baked_png:
            r.use_sequencer = True
            r.use_compositing = False
        if from_baked_png:
            scene.view_settings.view_transform = "Standard"
            scene.view_settings.look = "None"
            scene.view_settings.exposure = 0.0
    else:
        raise ValueError(
            f"Unknown output mode '{mode}'. Expected 'png_sequence', 'exr_sequence', "
            f"'mp4_h264', or 'prores_422'."
        )

    return {
        "mode": mode_key,
        "filepath": r.filepath,
        "media_type": img.media_type,
        "file_format": img.file_format,
        "color_mode": img.color_mode,
        "color_depth": img.color_depth,
    }


if __name__ == "__main__":
    summary = apply_cycles_cinematic(preset="production")
    out_summary = configure_output_format(mode="exr_sequence")
    print("Cycles configured:", summary)
    print("Output configured:", out_summary)

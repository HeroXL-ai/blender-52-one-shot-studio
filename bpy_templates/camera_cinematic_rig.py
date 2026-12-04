"""Cinematic Camera Rig, Slotted Actions Animation & Desynchronized Shake (Blender 5.2 LTS).

Implements Playbook 04 (Kamera-Physik, Animation, Rigs & Kino-Optik) using
100% Blender 5.2 LTS native APIs:
    - Slotted Actions API (``action.layers -> strips -> channelbag(slot).fcurves``),
      never touching removed ``action.fcurves``
    - Dedicated Target & Focus Empties (Focus linked via ``COPY_LOCATION`` with
      ``use_offset = True`` for effortless focus pulls)
    - Physical Full-Frame / Cinema lens settings, polygonal aperture blades,
      optional anamorphic ``aperture_ratio``, Rule-of-Thirds guides, dark passepartout
    - Desynchronized per-axis ``FModifierNoise`` (``blend_type = 'ADD'``) for
      realistic ``tripod_breath`` or ``handheld`` micro-motion

Deutsche Blender-5.2-UI-Pfade:
    - Objektdaten-Eigenschaften (Kamera) -> Objektiv / Schärfentiefe / Ansichtsfenster-Darstellung
    - Objekt-Beschränkungen -> Gedämpfte Verfolgung (Damped Track) / Position kopieren
    - Graph-Editor -> Seitenleiste (N) -> Modifikatoren -> Rauschen (Noise)
"""

from __future__ import annotations

import math
from typing import Any, Sequence

import bpy


def _ensure_collection(scene: bpy.types.Scene, name: str) -> bpy.types.Collection:
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
    if col.name not in scene.collection.children:
        scene.collection.children.link(col)
    return col


def get_action_fcurves(
    action: bpy.types.Action | None,
    slot: Any | None = None,
) -> list[bpy.types.FCurve]:
    """Safely retrieve F-Curves from a Blender 5.2 Slotted Action.

    Replaces removed ``action.fcurves`` (Blender 5.0+ breaking change). Iterates
    ``action.layers -> strips -> channelbag(slot)`` (or all ``channelbags`` if
    no specific slot is provided), with a safe fallback for legacy actions.

    Args:
        action: Blender ``Action`` datablock.
        slot: Optional ``ActionSlot`` (typically ``obj.animation_data.action_slot``).

    Returns:
        List of matching ``FCurve`` objects.
    """
    if action is None:
        return []

    fcurves: list[bpy.types.FCurve] = []
    if hasattr(action, "layers"):
        for layer in action.layers:
            for strip in layer.strips:
                if slot is not None and hasattr(strip, "channelbag"):
                    cb = strip.channelbag(slot)
                    if cb is not None:
                        fcurves.extend(cb.fcurves)
                elif hasattr(strip, "channelbags"):
                    for cb in strip.channelbags:
                        fcurves.extend(cb.fcurves)
        return fcurves

    # Defensive legacy fallback (never triggered on Blender 5.x Slotted Actions)
    if hasattr(action, "fcurves"):
        return list(action.fcurves)
    return fcurves


def create_cinematic_camera_rig(
    name: str = "Main_Cam",
    location: Sequence[float] = (0.0, -4.5, 1.6),
    target_location: Sequence[float] = (0.0, 0.0, 0.8),
    lens: float = 85.0,
    sensor_width: float = 36.0,
    fstop: float = 2.8,
    aperture_blades: int = 7,
    aperture_ratio: float = 1.0,
    use_dof: bool = True,
    passepartout: float = 0.9,
    collection_name: str = "Camera_Rig",
    scene: bpy.types.Scene | None = None,
) -> dict[str, Any]:
    """Build a studio camera rig with Target Empty, Focus Empty, DoF & framing guides.

    The Focus Empty copies the Target Empty's location with ``use_offset = True``
    so focus automatically follows the subject while still allowing independent
    focus pulls in the viewport.

    Returns:
        Dictionary with keys ``'camera'``, ``'target'``, ``'focus'``, ``'collection'``.
    """
    scene = scene or bpy.context.scene
    col = _ensure_collection(scene, collection_name)

    cam_data = bpy.data.cameras.new(name=name)
    cam_data.type = "PERSP"
    cam_data.lens = float(lens)
    cam_data.sensor_width = float(sensor_width)
    cam_data.sensor_fit = "HORIZONTAL"
    cam_data.clip_start = 0.05
    cam_data.clip_end = 500.0

    # Framing & monitor guides (Kompositionshilfen & Passepartout)
    cam_data.show_composition_thirds = True
    cam_data.show_limits = True
    cam_data.show_name = True
    cam_data.passepartout_alpha = float(passepartout)

    # Pivot Empty holds world location & DAMPED_TRACK so child cam_obj can apply
    # true 3-axis local rotational camera shake AFTER tracking!
    pivot_empty = bpy.data.objects.new(f"{name}_Pivot", None)
    pivot_empty.empty_display_type = "PLAIN_AXES"
    pivot_empty.empty_display_size = 0.25
    pivot_empty.location = (float(location[0]), float(location[1]), float(location[2]))
    pivot_empty["is_camera_rig_pivot"] = True
    col.objects.link(pivot_empty)

    cam_obj = bpy.data.objects.new(name=name, object_data=cam_data)
    cam_obj.parent = pivot_empty
    cam_obj.location = (0.0, 0.0, 0.0)
    cam_obj.rotation_euler = (0.0, 0.0, 0.0)
    col.objects.link(cam_obj)

    # Target Empty (Blickziel)
    target_empty = bpy.data.objects.new(f"{name}_Target", None)
    target_empty.empty_display_type = "CIRCLE"
    target_empty.empty_display_size = 0.18
    target_empty.show_in_front = True
    target_empty.location = (
        float(target_location[0]),
        float(target_location[1]),
        float(target_location[2]),
    )
    col.objects.link(target_empty)

    # Focus Empty (Schärfeebene — follows Target with offset enabled for Focus Pulls)
    focus_empty = bpy.data.objects.new(f"{name}_Focus", None)
    focus_empty.empty_display_type = "SPHERE"
    focus_empty.empty_display_size = 0.12
    focus_empty.show_in_front = True
    focus_empty.location = (0.0, 0.0, 0.0)
    col.objects.link(focus_empty)

    copy_loc = focus_empty.constraints.new(type="COPY_LOCATION")
    copy_loc.target = target_empty
    copy_loc.use_offset = True

    # Gimbal-stable Damped Track constraint on Pivot (-Z looks at Target)
    damped = pivot_empty.constraints.new(type="DAMPED_TRACK")
    damped.target = target_empty
    damped.track_axis = "TRACK_NEGATIVE_Z"

    # Physical Depth of Field (Schärfentiefe)
    cam_data.dof.use_dof = bool(use_dof)
    cam_data.dof.focus_object = focus_empty
    cam_data.dof.aperture_fstop = max(0.95, float(fstop))
    cam_data.dof.aperture_blades = int(aperture_blades)
    cam_data.dof.aperture_rotation = math.radians(15.0)
    cam_data.dof.aperture_ratio = float(aperture_ratio)

    scene.camera = cam_obj

    return {
        "camera": cam_obj,
        "pivot": pivot_empty,
        "target": target_empty,
        "focus": focus_empty,
        "collection": col,
    }


def animate_camera_move(
    cam_obj: bpy.types.Object,
    start_loc: Sequence[float],
    end_loc: Sequence[float],
    frame_start: int = 1,
    frame_end: int = 120,
    interpolation: str = "BEZIER",
    easing: str = "AUTO",
    linear_cut: bool = False,
) -> list[bpy.types.FCurve]:
    """Animate camera location between two points using Blender 5.2 Slotted Actions.

    Automatically moves the rig's ``pivot`` Empty when ``cam_obj`` is parented
    to a ``create_cinematic_camera_rig()`` pivot, keeping local camera shake clean.

    Args:
        cam_obj: Camera (or rig pivot) object to animate.
        start_loc: ``(x, y, z)`` position at ``frame_start``.
        end_loc: ``(x, y, z)`` position at ``frame_end``.
        frame_start: Start frame number.
        frame_end: End frame number.
        interpolation: Keyframe interpolation (``'BEZIER'``, ``'LINEAR'``, etc.).
        easing: Keyframe easing mode (``'AUTO'``, ``'EASE_IN'``, ``'EASE_OUT'``, ``'EASE_IN_OUT'``).
        linear_cut: Convenience flag for edited montage shots; forces ``'LINEAR'``
            so camera motion never decelerates before a cut.

    Returns:
        List of animated ``location`` F-Curves.
    """
    move_obj = (
        cam_obj.parent
        if cam_obj.parent is not None and cam_obj.parent.get("is_camera_rig_pivot")
        else cam_obj
    )

    move_obj.location = (float(start_loc[0]), float(start_loc[1]), float(start_loc[2]))
    move_obj.keyframe_insert(data_path="location", frame=int(frame_start))

    move_obj.location = (float(end_loc[0]), float(end_loc[1]), float(end_loc[2]))
    move_obj.keyframe_insert(data_path="location", frame=int(frame_end))

    interp_mode = "LINEAR" if linear_cut else interpolation.upper()
    easing_mode = easing.upper()

    ad = move_obj.animation_data
    fcurves = get_action_fcurves(ad.action if ad else None, ad.action_slot if ad else None)
    loc_fcurves = [fc for fc in fcurves if fc.data_path == "location"]

    for fc in loc_fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = interp_mode
            if interp_mode == "BEZIER":
                kp.easing = easing_mode
        fc.update()

    return loc_fcurves


_SHAKE_PRESETS: dict[str, dict[str, Any]] = {
    "tripod_breath": {
        "strength": (0.004, 0.0032, 0.0025),
        "scale": (40.0, 47.0, 54.0),
        "depth": 1,
    },
    "handheld": {
        "strength": (0.018, 0.015, 0.012),
        "scale": (18.0, 22.0, 25.0),
        "depth": 2,
    },
}


def add_subtle_camera_shake(
    cam_obj: bpy.types.Object,
    preset: str = "tripod_breath",
    seed_offset: float = 0.0,
) -> list[bpy.types.FModifierNoise]:
    """Add desynchronized additive ``FModifierNoise`` shake on rotation X/Y/Z.

    Uses distinct per-axis ``phase`` and ``scale`` values (anti-pendulum rule)
    and ``blend_type = 'ADD'`` so existing keyframes are preserved.

    Note:
        If the camera uses a ``DAMPED_TRACK`` constraint, rotation modifiers are
        evaluated before constraints unless applied on a child or offset; for
        maximum reliability, this helper adds the noise modifiers directly on
        ``cam_obj``'s ``rotation_euler`` F-Curves (and works cleanly alongside
        unconstrained cameras or Target Empty tracking).

    Args:
        cam_obj: Camera (or target) object.
        preset: ``'tripod_breath'`` (subtle breathing, ~0.23 deg) or
            ``'handheld'`` (documentary operator feel, ~1.0 deg).
        seed_offset: Phase shift offset to decorrelate multiple cameras.

    Returns:
        List of created ``FModifierNoise`` modifiers.
    """
    preset_key = preset.lower()
    if preset_key not in _SHAKE_PRESETS:
        raise ValueError(f"Unknown shake preset '{preset}'. Expected one of: {tuple(_SHAKE_PRESETS)}")

    cfg = _SHAKE_PRESETS[preset_key]
    phases = (1.7 + float(seed_offset), 47.3 + float(seed_offset), 113.9 + float(seed_offset))

    # Ensure rotation_euler F-Curves exist in Blender 5.2 Slotted Action channelbag
    ad = cam_obj.animation_data
    existing = get_action_fcurves(ad.action if ad else None, ad.action_slot if ad else None)
    rot_axes_present = {fc.array_index for fc in existing if fc.data_path == "rotation_euler"}
    if len(rot_axes_present) < 3:
        frame = bpy.context.scene.frame_current
        cam_obj.keyframe_insert(data_path="rotation_euler", frame=frame)
        ad = cam_obj.animation_data
        existing = get_action_fcurves(ad.action if ad else None, ad.action_slot if ad else None)

    created_mods: list[bpy.types.FModifierNoise] = []
    for axis in range(3):
        fc = next(
            (f for f in existing if f.data_path == "rotation_euler" and f.array_index == axis),
            None,
        )
        if fc is None:
            continue

        # Replace any previously added studio shake noise modifier to keep idempotent
        for old_mod in [m for m in fc.modifiers if m.type == "NOISE"]:
            fc.modifiers.remove(old_mod)

        mod = fc.modifiers.new(type="NOISE")
        mod.blend_type = "ADD"
        mod.strength = cfg["strength"][axis]
        mod.scale = cfg["scale"][axis]
        mod.depth = cfg["depth"]
        mod.phase = phases[axis]
        created_mods.append(mod)

    return created_mods


if __name__ == "__main__":
    rig = create_cinematic_camera_rig()
    animate_camera_move(rig["camera"], (0.0, -4.5, 1.6), (1.2, -4.0, 1.8), 1, 120)
    mods = add_subtle_camera_shake(rig["camera"], preset="tripod_breath")
    print(f"Camera rig ready: {rig['camera'].name} ({len(mods)} shake noise modifiers)")

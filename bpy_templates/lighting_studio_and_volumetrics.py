"""Studio Lighting, Separated HDRI World, Procedural Gobos & Volumetrics (Blender 5.2 LTS).

Implements Playbook 02 (Licht, Schatten & Atmosphäre) using Blender 5.2.3 LTS
native APIs:
    - Native Kelvin color temperature on all lights (``light.use_temperature = True``)
    - Zero ``use_nodes`` deprecation warnings on Materials, Worlds, and Lights
    - Blender 5.2 ``ShaderNodeTexSky`` (`SINGLE_SCATTERING`) fallback when no HDRI file is supplied
    - Local bounded Volumetric Fog Domain with ``display_type = 'BOUNDS'`` and
      ``ShaderNodeVolumePrincipled`` + ``ShaderNodeTexNoise`` (no removed Musgrave)

Deutsche Blender-5.2-UI-Pfade:
    - Welt-Eigenschaften -> Oberfläche -> Hintergrund (Stärke auf 0.0 gegen „graue Suppe“)
    - Objektdaten-Eigenschaften (Licht) -> Farbe / Temperatur (Kelvin) / Streuung (Spread)
    - Objekteigenschaften -> Sichtbarkeit -> Strahlensichtbarkeit (Kamera / Schatten / Volumen)
"""

from __future__ import annotations

import math
import os
from typing import Any, Sequence

import bmesh
import bpy
from mathutils import Vector


def _ensure_collection(scene: bpy.types.Scene, name: str) -> bpy.types.Collection:
    """Get or create a collection linked to ``scene.collection``."""
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
    if col.name not in scene.collection.children:
        scene.collection.children.link(col)
    return col


def _ensure_world(scene: bpy.types.Scene) -> bpy.types.World:
    """Ensure ``scene.world`` and its node_tree exist without deprecation warnings."""
    world = scene.world
    if world is None:
        world = bpy.data.worlds.new("Studio_World")
        scene.world = world
    if world.node_tree is None:
        world.use_nodes = True
    return world


def _ensure_material_tree(mat: bpy.types.Material) -> bpy.types.NodeTree:
    """Return ``mat.node_tree`` cleanly without triggering Blender 5.2 deprecation warnings."""
    if mat.node_tree is None:
        mat.use_nodes = True
    return mat.node_tree


def _as_rgba(color: Sequence[float]) -> tuple[float, float, float, float]:
    vals = [float(v) for v in color]
    if len(vals) == 3:
        return (vals[0], vals[1], vals[2], 1.0)
    return (vals[0], vals[1], vals[2], vals[3])


def _aim_object_at(obj: bpy.types.Object, target_location: Sequence[float]) -> None:
    """Orient an object's -Z axis toward ``target_location`` with +Y up."""
    direction = Vector(target_location) - obj.location
    if direction.length > 1e-6:
        obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def clear_default_world_gray(
    scene: bpy.types.Scene | None = None,
    strength: float = 0.0,
) -> bpy.types.World:
    """Eliminate Blender's default flat grey world light ("graue Suppe").

    Sets the world Background node strength to ``0.0`` (or a controlled low value)
    so studio lights establish real shadow hierarchy and contrast.
    """
    scene = scene or bpy.context.scene
    world = _ensure_world(scene)
    nt = world.node_tree
    bg = next((n for n in nt.nodes if n.bl_idname == "ShaderNodeBackground"), None)
    if bg is None:
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputWorld")
        bg = nt.nodes.new("ShaderNodeBackground")
        nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    bg.inputs["Color"].default_value = (0.01, 0.01, 0.012, 1.0)
    bg.inputs["Strength"].default_value = float(strength)
    return world


def setup_hdri_separated(
    scene: bpy.types.Scene | None = None,
    hdri_path: str | None = None,
    lighting_strength: float = 0.6,
    rotation_z_deg: float = 0.0,
    bg_color: Sequence[float] = (0.015, 0.015, 0.018, 1.0),
    bg_strength: float = 1.0,
) -> bpy.types.World:
    """Separate world lighting/reflections from the camera backdrop via ``Is Camera Ray``.

    If ``hdri_path`` points to a valid image file, loads an ``Environment Texture``
    with Z-rotation control. When ``hdri_path`` is ``None`` (or missing), falls back
    to Blender 5.2's physical ``ShaderNodeTexSky`` (``SINGLE_SCATTERING``, no harsh
    sun disc) so reflections and soft fill still look natural out of the box.
    """
    scene = scene or bpy.context.scene
    world = _ensure_world(scene)
    nt = world.node_tree
    nt.nodes.clear()
    links = nt.links

    out = nt.nodes.new("ShaderNodeOutputWorld")
    out.location = (650, 0)

    mix_shader = nt.nodes.new("ShaderNodeMixShader")
    mix_shader.location = (400, 0)

    light_path = nt.nodes.new("ShaderNodeLightPath")
    light_path.location = (120, 260)

    bg_light = nt.nodes.new("ShaderNodeBackground")
    bg_light.label = "Lighting / GI / Reflections"
    bg_light.location = (120, 40)
    bg_light.inputs["Strength"].default_value = float(lighting_strength)

    bg_cam = nt.nodes.new("ShaderNodeBackground")
    bg_cam.label = "Camera Backdrop"
    bg_cam.location = (120, -160)
    bg_cam.inputs["Color"].default_value = _as_rgba(bg_color)
    bg_cam.inputs["Strength"].default_value = float(bg_strength)

    resolved_path = bpy.path.abspath(hdri_path) if hdri_path else ""
    if hdri_path and os.path.isfile(resolved_path):
        tex_coord = nt.nodes.new("ShaderNodeTexCoord")
        tex_coord.location = (-680, 40)

        mapping = nt.nodes.new("ShaderNodeMapping")
        mapping.location = (-460, 40)
        mapping.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(rotation_z_deg))

        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.location = (-180, 40)
        env.image = bpy.data.images.load(resolved_path, check_existing=True)

        links.new(tex_coord.outputs["Generated"], mapping.inputs["Vector"])
        links.new(mapping.outputs["Vector"], env.inputs["Vector"])
        links.new(env.outputs["Color"], bg_light.inputs["Color"])
    else:
        # Procedural physical Sky Texture fallback (Blender 5.2 SINGLE_SCATTERING)
        sky = nt.nodes.new("ShaderNodeTexSky")
        sky.location = (-180, 40)
        sky.sky_type = "SINGLE_SCATTERING"
        sky.sun_disc = False
        sky.sun_elevation = math.radians(28.0)
        sky.sun_rotation = math.radians(rotation_z_deg)
        sky.air_density = 1.2
        sky.ozone_density = 1.0
        links.new(sky.outputs["Color"], bg_light.inputs["Color"])

    links.new(light_path.outputs["Is Camera Ray"], mix_shader.inputs[0])
    links.new(bg_light.outputs["Background"], mix_shader.inputs[1])
    links.new(bg_cam.outputs["Background"], mix_shader.inputs[2])
    links.new(mix_shader.outputs["Shader"], out.inputs["Surface"])

    return world


def _add_area_softbox(
    col: bpy.types.Collection,
    name: str,
    location: tuple[float, float, float],
    target_empty: bpy.types.Object,
    size_x: float,
    size_y: float,
    energy: float,
    temperature: float,
    spread_deg: float,
    visible_volume_scatter: bool = True,
) -> bpy.types.Object:
    light_data = bpy.data.lights.new(name=name, type="AREA")
    light_data.shape = "RECTANGLE"
    light_data.size = float(size_x)
    light_data.size_y = float(size_y)
    light_data.energy = float(energy)
    light_data.normalize = True
    light_data.spread = math.radians(float(spread_deg))
    light_data.use_temperature = True
    light_data.temperature = float(temperature)

    light_obj = bpy.data.objects.new(name=name, object_data=light_data)
    light_obj.location = location
    light_obj.visible_camera = False
    light_obj.visible_volume_scatter = bool(visible_volume_scatter)
    col.objects.link(light_obj)

    track = light_obj.constraints.new(type="TRACK_TO")
    track.target = target_empty
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"

    return light_obj


def create_studio_three_point_rig(
    target_location: Sequence[float] = (0.0, 0.0, 0.5),
    scale: float = 1.0,
    key_energy: float = 350.0,
    key_temp: float = 4600.0,
    key_spread_deg: float = 65.0,
    fill_energy: float = 70.0,
    fill_temp: float = 6800.0,
    rim_energy: float = 220.0,
    rim_temp: float = 7200.0,
    add_negative_fill: bool = True,
    collection_name: str = "Studio_Lighting",
    scene: bpy.types.Scene | None = None,
) -> dict[str, Any]:
    """Create a cinematic 3-point softbox rig with native Kelvin temperatures.

    Uses Reverse-Key placement (warm Key opposite/side of camera, cool low Fill,
    crisp Rim/Kicker) plus an optional matte-black Negative Fill flag plane to
    absorb unwanted diffuse bounce and sharpen silhouette contrast.
    """
    scene = scene or bpy.context.scene
    col = _ensure_collection(scene, collection_name)
    tx, ty, tz = float(target_location[0]), float(target_location[1]), float(target_location[2])
    s = float(scale)

    target = bpy.data.objects.new("Studio_Light_Target", None)
    target.empty_display_type = "PLAIN_AXES"
    target.empty_display_size = 0.25 * s
    target.location = (tx, ty, tz)
    col.objects.link(target)

    # 1. Warm Reverse-Key Softbox (Hauptlicht)
    key = _add_area_softbox(
        col=col,
        name="Studio_Key_Softbox",
        location=(tx - 2.6 * s, ty + 1.8 * s, tz + 2.2 * s),
        target_empty=target,
        size_x=1.6 * s,
        size_y=1.0 * s,
        energy=key_energy * (s * s),
        temperature=key_temp,
        spread_deg=key_spread_deg,
        visible_volume_scatter=True,
    )

    # 2. Cool Soft Fill (Aufhelllicht — volume scatter off so it never fog-glows!)
    fill = _add_area_softbox(
        col=col,
        name="Studio_Fill_Softbox",
        location=(tx + 3.2 * s, ty - 2.0 * s, tz + 1.4 * s),
        target_empty=target,
        size_x=2.6 * s,
        size_y=1.8 * s,
        energy=fill_energy * (s * s),
        temperature=fill_temp,
        spread_deg=110.0,
        visible_volume_scatter=False,
    )

    # 3. Crisp Cool Rim / Kicker (Kantenlicht)
    rim = _add_area_softbox(
        col=col,
        name="Studio_Rim_Kicker",
        location=(tx + 2.1 * s, ty + 2.8 * s, tz + 1.8 * s),
        target_empty=target,
        size_x=0.65 * s,
        size_y=1.4 * s,
        energy=rim_energy * (s * s),
        temperature=rim_temp,
        spread_deg=45.0,
        visible_volume_scatter=True,
    )

    neg_fill_obj: bpy.types.Object | None = None
    if add_negative_fill:
        mesh = bpy.data.meshes.new("Studio_Negative_Fill_Mesh")
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1.4 * s)
        bm.to_mesh(mesh)
        bm.free()

        neg_fill_obj = bpy.data.objects.new("Studio_Negative_Fill", mesh)
        neg_fill_obj.location = (tx + 2.2 * s, ty - 0.6 * s, tz + 0.9 * s)
        _aim_object_at(neg_fill_obj, (tx, ty, tz))
        neg_fill_obj.visible_camera = False
        neg_fill_obj.visible_shadow = False  # Absorbs bounce without casting hard light block

        mat = bpy.data.materials.new("Mat_Negative_Fill_Flag")
        nt = _ensure_material_tree(mat)
        bsdf = next((n for n in nt.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled"), None)
        if bsdf is not None:
            bsdf.inputs["Base Color"].default_value = (0.012, 0.012, 0.014, 1.0)
            bsdf.inputs["Roughness"].default_value = 0.96
            bsdf.inputs["Specular IOR Level"].default_value = 0.05
        neg_fill_obj.data.materials.append(mat)
        col.objects.link(neg_fill_obj)

    return {
        "collection": col,
        "target": target,
        "key": key,
        "fill": fill,
        "rim": rim,
        "negative_fill": neg_fill_obj,
    }


def create_gobo_spotlight(
    name: str = "Gobo_Key",
    location: Sequence[float] = (3.0, -3.0, 3.5),
    target_location: Sequence[float] = (0.0, 0.0, 0.5),
    energy: float = 800.0,
    temperature: float = 4200.0,
    spot_size_deg: float = 45.0,
    shadow_soft_size: float = 0.03,
    pattern: str = "noise",
    pattern_scale: float = 6.0,
    collection_name: str = "Studio_Lighting",
    scene: bpy.types.Scene | None = None,
) -> bpy.types.Object:
    """Create a Cycles procedural Gobo projector spotlight (Blender 5.2 warning-free).

    Uses ``Texture Coordinate [Normal]`` + ``Mapping (0.5, 0.5)`` so pattern
    scale stays independent of ``spot_size``. Works natively in Blender 5.2
    without touching deprecated ``SpotLight.use_nodes``.

    Args:
        pattern: ``'noise'`` (organic canopy / dappled shadows) or ``'blinds'``
            (architectural window venetian blinds).
    """
    scene = scene or bpy.context.scene
    col = _ensure_collection(scene, collection_name)

    spot_data = bpy.data.lights.new(name=name, type="SPOT")
    spot_data.energy = float(energy)
    spot_data.use_temperature = True
    spot_data.temperature = float(temperature)
    spot_data.spot_size = math.radians(float(spot_size_deg))
    spot_data.spot_blend = 0.2
    spot_data.shadow_soft_size = float(shadow_soft_size)

    # In Blender 5.2, new lights already possess a ShaderNodeTree by default.
    nt = spot_data.node_tree
    if nt is None:
        spot_data.use_nodes = True
        nt = spot_data.node_tree

    nt.nodes.clear()
    links = nt.links

    out = nt.nodes.new("ShaderNodeOutputLight")
    out.location = (550, 0)

    em = nt.nodes.new("ShaderNodeEmission")
    em.location = (300, 0)
    em.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.location = (20, 0)

    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.location = (-480, 0)
    mapping.inputs["Location"].default_value = (0.5, 0.5, 0.0)

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-700, 0)

    pat_key = pattern.lower()
    if pat_key == "blinds":
        tex = nt.nodes.new("ShaderNodeTexWave")
        tex.location = (-230, 0)
        tex.wave_type = "BANDS"
        tex.bands_direction = "Y"
        tex.inputs["Scale"].default_value = float(pattern_scale)
        tex.inputs["Distortion"].default_value = 0.0
        ramp.color_ramp.elements[0].position = 0.35
        ramp.color_ramp.elements[1].position = 0.45
        pattern_out = tex.outputs[1]  # Factor
    else:
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.location = (-230, 0)
        tex.noise_type = "FBM"
        tex.inputs["Scale"].default_value = float(pattern_scale)
        tex.inputs["Detail"].default_value = 6.0
        tex.inputs["Roughness"].default_value = 0.65
        ramp.color_ramp.elements[0].position = 0.42
        ramp.color_ramp.elements[1].position = 0.60
        pattern_out = tex.outputs[0]  # Factor

    links.new(tex_coord.outputs["Normal"], mapping.inputs["Vector"])
    links.new(mapping.outputs["Vector"], tex.inputs["Vector"])
    links.new(pattern_out, ramp.inputs[0])  # Factor
    links.new(ramp.outputs["Color"], em.inputs["Strength"])
    links.new(em.outputs["Emission"], out.inputs["Surface"])

    spot_obj = bpy.data.objects.new(name=name, object_data=spot_data)
    spot_obj.location = (float(location[0]), float(location[1]), float(location[2]))
    _aim_object_at(spot_obj, target_location)
    col.objects.link(spot_obj)

    return spot_obj


def create_volumetric_fog_domain(
    name: str = "Volumetric_Fog_Domain",
    center: Sequence[float] = (0.0, 0.0, 1.5),
    size: Sequence[float] = (10.0, 10.0, 5.0),
    density: float = 0.015,
    anisotropy: float = 0.62,
    color: Sequence[float] = (0.85, 0.9, 1.0, 1.0),
    noise_variation: bool = True,
    noise_scale: float = 0.35,
    collection_name: str = "Studio_Lighting",
    scene: bpy.types.Scene | None = None,
) -> bpy.types.Object:
    """Create a local bounded Volumetric Fog Cube with Cycles step optimization.

    Always preferred over an infinite World Volume: avoids extinguishing distant
    lights, renders cleanly as ``BOUNDS`` in the viewport, disables shadow rays
    on the volume box for faster Cycles convergence, and modulates density with
    3D ``ShaderNodeTexNoise`` when ``noise_variation=True``.
    """
    scene = scene or bpy.context.scene
    col = _ensure_collection(scene, collection_name)

    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = float(size[0]), float(size[1]), float(size[2])
    for v in bm.verts:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
    bm.to_mesh(mesh)
    bm.free()

    vol_obj = bpy.data.objects.new(name, mesh)
    vol_obj.location = (float(center[0]), float(center[1]), float(center[2]))
    vol_obj.display_type = "BOUNDS"
    vol_obj.visible_shadow = False  # Major Cycles speed boost for fog domains
    col.objects.link(vol_obj)

    mat = bpy.data.materials.new(f"Mat_{name}")
    nt = _ensure_material_tree(mat)
    nt.nodes.clear()
    links = nt.links

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (450, 0)

    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.location = (120, 0)
    vol.inputs["Color"].default_value = _as_rgba(color)
    vol.inputs["Anisotropy"].default_value = float(anisotropy)
    vol.inputs["Density"].default_value = float(density)
    vol.inputs["Emission Strength"].default_value = 0.0
    links.new(vol.outputs["Volume"], out.inputs["Volume"])

    if noise_variation:
        tex_coord = nt.nodes.new("ShaderNodeTexCoord")
        tex_coord.location = (-620, -60)

        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.location = (-380, -60)
        noise.noise_dimensions = "3D"
        noise.inputs["Scale"].default_value = float(noise_scale)
        noise.inputs["Detail"].default_value = 4.0
        noise.inputs["Roughness"].default_value = 0.55

        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.location = (-130, -60)
        mr.clamp = True
        mr.inputs["From Min"].default_value = 0.30
        mr.inputs["From Max"].default_value = 0.75
        mr.inputs["To Min"].default_value = float(density) * 0.25
        mr.inputs["To Max"].default_value = float(density) * 1.5

        links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
        links.new(noise.outputs[0], mr.inputs["Value"])
        links.new(mr.outputs["Result"], vol.inputs["Density"])

    vol_obj.data.materials.append(mat)

    # Optimize Cycles volumetric stepping for clean, fast ray-marching
    if hasattr(scene, "cycles"):
        scene.cycles.volume_step_rate = 0.5 if noise_variation else 1.0
        scene.cycles.volume_max_steps = 256

    return vol_obj


if __name__ == "__main__":
    clear_default_world_gray()
    rig = create_studio_three_point_rig()
    gobo = create_gobo_spotlight()
    fog = create_volumetric_fog_domain()
    print("Studio lighting ready:", list(rig.keys()), gobo.name, fog.name)

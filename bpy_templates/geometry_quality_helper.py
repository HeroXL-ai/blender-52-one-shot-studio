"""Geometry Quality, Weighted Normals, Studio Cyclorama & Subtle Warbles (Blender 5.2 LTS).

Implements Playbook 05 (Modeling, Geometry Nodes & Physik-Experimente) with
100% Blender 5.2.3 LTS safe APIs:
    - Safe ``transform_apply(scale=True)`` via ``bpy.context.temp_override``
    - Blender 5.2 ``bpy.ops.object.shade_smooth_by_angle`` (ZERO removed ``use_auto_smooth``!)
    - Non-destructive ``BEVEL`` (``MITER_ARC``) + ``WEIGHTED_NORMAL`` (``FACE_AREA``,
      ``weight=50``, ``use_pin_to_last=True``) hard-surface stack
    - Seamless Studio Infinity Cyclorama wall (Hohlkehle) built cleanly in ``bmesh``
    - Ian Hubert-style subtle geometric ``add_subtle_warble`` displacement

Deutsche Blender-5.2-UI-Pfade:
    - Objekt -> Anwenden -> Skalierung (Strg+A)
    - Objekt -> Nach Winkel glatt schattieren (Shade Smooth by Angle)
    - Modifikatoren -> Generieren -> Fase (Bevel) / Normalen -> Gewichtete Normalen
    - Modifikatoren -> Verformen -> Verschieben (Displace)
"""

from __future__ import annotations

import math
from typing import Sequence

import bmesh
import bpy


def _ensure_collection(scene: bpy.types.Scene, name: str | None) -> bpy.types.Collection:
    if not name:
        return scene.collection
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
    if col.name not in scene.collection.children:
        scene.collection.children.link(col)
    return col


def _get_or_new_modifier(
    obj: bpy.types.Object,
    name: str,
    mod_type: str,
) -> bpy.types.Modifier:
    existing = obj.modifiers.get(name)
    if existing is not None and existing.type == mod_type:
        return existing
    if existing is not None:
        obj.modifiers.remove(existing)
    return obj.modifiers.new(name=name, type=mod_type)


def prepare_studio_mesh(
    obj: bpy.types.Object,
    apply_scale: bool = True,
    bevel_width: float = 0.003,
    bevel_segments: int = 3,
    bevel_angle_deg: float = 30.0,
    miter_outer: str = "MITER_ARC",
    use_weighted_normals: bool = True,
    smooth_angle_deg: float = 35.0,
) -> bpy.types.Object:
    """Prepare any hard-surface mesh for photorealistic studio rendering.

    Applies scale safely, runs Blender 5.2 ``shade_smooth_by_angle`` (no legacy
    ``use_auto_smooth``), adds a non-destructive ``BEVEL`` modifier with
    ``MITER_ARC`` corners, and pins a ``WEIGHTED_NORMAL`` modifier at the bottom
    of the stack to eliminate bent pillow-shading on flat faces.

    Args:
        obj: Target mesh object.
        apply_scale: Apply object scale to ``(1, 1, 1)`` before beveling.
        bevel_width: Edge highlight bevel width in meters (typical ``0.001..0.005``).
        bevel_segments: Bevel segment count (``2..3`` for clean specular highlights).
        bevel_angle_deg: Angle threshold in degrees for ``limit_method = 'ANGLE'``.
        miter_outer: Outer corner miter mode (``'MITER_ARC'``, ``'MITER_PATCH'``, ``'MITER_SHARP'``).
        use_weighted_normals: Append ``WEIGHTED_NORMAL`` (``FACE_AREA``, ``weight=50``).
        smooth_angle_deg: Threshold angle for Blender 5.2 ``shade_smooth_by_angle``.

    Returns:
        The prepared ``bpy.types.Object``.
    """
    if obj.type != "MESH":
        raise TypeError(f"Expected a MESH object, got '{obj.name}' of type '{obj.type}'")

    # Ensure object is linked to the active view layer before calling operators
    override = {
        "active_object": obj,
        "object": obj,
        "selected_objects": [obj],
        "selected_editable_objects": [obj],
    }

    with bpy.context.temp_override(**override):
        if apply_scale:
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(float(smooth_angle_deg)))

    if bevel_width > 0.0:
        bev = _get_or_new_modifier(obj, "Studio_Bevel", "BEVEL")
        bev.width = float(bevel_width)
        bev.segments = int(bevel_segments)
        bev.limit_method = "ANGLE"
        bev.angle_limit = math.radians(float(bevel_angle_deg))
        bev.miter_outer = miter_outer
        bev.harden_normals = False
        bev.use_clamp_overlap = True

    if use_weighted_normals:
        wn = _get_or_new_modifier(obj, "Studio_WeightedNormal", "WEIGHTED_NORMAL")
        wn.mode = "FACE_AREA"
        wn.weight = 50
        wn.keep_sharp = False
        wn.use_pin_to_last = True

    return obj


def add_studio_backdrop_cyc(
    name: str = "Studio_Cyc",
    width: float = 8.0,
    depth: float = 8.0,
    height: float = 4.0,
    bend_radius: float = 1.2,
    base_color: Sequence[float] = (0.14, 0.145, 0.155, 1.0),
    roughness: float = 0.82,
    collection_name: str | None = None,
    scene: bpy.types.Scene | None = None,
) -> bpy.types.Object:
    """Create a seamless studio infinity cyclorama wall (Hohlkehle).

    Constructs an L-profile floor + back wall in ``bmesh``, bevels the corner
    seam with ``bend_radius`` and 16 smooth segments, enables smooth shading,
    and assigns a matte non-reflective albedo material (safe under AgX).

    Args:
        name: Object & mesh name.
        width: Total cyclorama width along X in meters.
        depth: Floor depth along Y in meters (extends from ``-depth/2`` to ``+depth/2``).
        height: Back wall height along Z in meters.
        bend_radius: Radius of the curved Hohlkehle transition in meters.
        base_color: Matte studio backdrop RGBA albedo (avoid pure white > 0.85!).
        roughness: Base matte roughness (recommended ``0.75..0.90``).
        collection_name: Optional collection to place the cyclorama in.
        scene: Target scene. Defaults to ``bpy.context.scene``.

    Returns:
        The created cyclorama ``bpy.types.Object``.
    """
    scene = scene or bpy.context.scene
    col = _ensure_collection(scene, collection_name)

    half_w = float(width) * 0.5
    half_d = float(depth) * 0.5
    h = float(height)
    safe_radius = min(float(bend_radius), half_d * 0.85, h * 0.85)

    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()

    # Build L-shaped profile: front floor edge -> corner seam -> top wall edge
    v_fl = bm.verts.new((-half_w, -half_d, 0.0))
    v_fr = bm.verts.new((half_w, -half_d, 0.0))
    v_bl = bm.verts.new((-half_w, half_d, 0.0))
    v_br = bm.verts.new((half_w, half_d, 0.0))
    v_tl = bm.verts.new((-half_w, half_d, h))
    v_tr = bm.verts.new((half_w, half_d, h))

    # Winding so normals point inward/upward (+Z on floor, -Y on back wall)
    bm.faces.new((v_fl, v_fr, v_br, v_bl))
    bm.faces.new((v_bl, v_br, v_tr, v_tl))
    bm.edges.ensure_lookup_table()

    corner_edge = bm.edges.get((v_bl, v_br))
    if corner_edge is not None and safe_radius > 0.0:
        bmesh.ops.bevel(
            bm,
            geom=[corner_edge],
            offset=safe_radius,
            offset_type="OFFSET",
            segments=16,
            profile=0.5,
            affect="EDGES",
            clamp_overlap=True,
        )

    for face in bm.faces:
        face.smooth = True

    bm.to_mesh(mesh)
    bm.free()

    cyc_obj = bpy.data.objects.new(name, mesh)
    col.objects.link(cyc_obj)

    # Matte non-reflective studio cyclorama material (Blender 5.2 safe, no use_nodes warning)
    mat = bpy.data.materials.new(f"Mat_{name}")
    nt = mat.node_tree
    if nt is None:
        mat.use_nodes = True
        nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled"), None)
    if bsdf is not None:
        rgba = (
            float(base_color[0]),
            float(base_color[1]),
            float(base_color[2]),
            float(base_color[3]) if len(base_color) >= 4 else 1.0,
        )
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = float(roughness)
        bsdf.inputs["Specular IOR Level"].default_value = 0.25
        bsdf.inputs["Diffuse Roughness"].default_value = 0.45

    cyc_obj.data.materials.append(mat)
    return cyc_obj


def add_subtle_warble(
    obj: bpy.types.Object,
    strength: float = 0.008,
    scale: float = 2.5,
    subdivisions: int = 2,
) -> bpy.types.DisplaceModifier:
    """Add Ian Hubert-style subtle geometric imperfection to break sterile straight lines.

    Optionally prepends a simple ``SUBSURF`` modifier when the mesh has very low
    vertex density, followed by a ``DISPLACE`` modifier driven by a procedural
    ``CLOUDS`` texture in Object space.

    Args:
        obj: Target mesh object.
        strength: Peak displacement amplitude in meters (keep subtle: ``0.003..0.015``).
        scale: Procedural noise scale (larger = gentler macro waviness).
        subdivisions: Simple subdivision levels added if ``subdivisions > 0`` and
            mesh vertex count is low (``< 200``).

    Returns:
        The created/updated ``DISPLACE`` modifier.
    """
    if obj.type != "MESH":
        raise TypeError(f"Expected a MESH object, got '{obj.name}' of type '{obj.type}'")

    if subdivisions > 0 and len(obj.data.vertices) < 200:
        sub = _get_or_new_modifier(obj, "Studio_Warble_Subdiv", "SUBSURF")
        sub.subdivision_type = "SIMPLE"
        sub.levels = int(subdivisions)
        sub.render_levels = int(subdivisions)

    tex_name = f"{obj.name}_Warble_Tex"
    tex = bpy.data.textures.get(tex_name)
    if tex is None or tex.type != "CLOUDS":
        tex = bpy.data.textures.new(tex_name, type="CLOUDS")
    tex.noise_scale = float(scale)
    tex.noise_depth = 2

    disp = _get_or_new_modifier(obj, "Studio_Warble_Displace", "DISPLACE")
    disp.texture = tex
    disp.texture_coords = "OBJECT"
    disp.mid_level = 0.5
    disp.strength = float(strength)

    return disp


if __name__ == "__main__":
    cyc = add_studio_backdrop_cyc()
    print(f"Studio cyclorama ready: {cyc.name} ({len(cyc.data.polygons)} polys)")

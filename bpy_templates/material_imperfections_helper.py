"""Physically Based Materials & Surface Imperfections Helper (Blender 5.2 LTS).

Implements Playbook 03 (Physikalische Materialien, PBR & Surface Imperfections)
with 100% Blender 5.2.3 LTS native shader nodes:
    - Zero ``Material.use_nodes`` deprecation warnings
    - Uses ``ShaderNodeTexNoise`` (``FBM`` + ``MULTIFRACTAL``, ``normalize=False``)
      instead of removed ``ShaderNodeTexMusgrave``
    - Uses ``ShaderNodeMix`` (``data_type='RGBA'``, exact indices 0/6/7 -> out 2)
      instead of removed ``ShaderNodeMixRGB``
    - Exact Blender 5.2 ``ShaderNodeBsdfPrincipled`` socket names (incl. ``Thin Wall``)
    - Cycles procedural Edge Wear via ``ShaderNodeBevel`` + ``ShaderNodeNewGeometry``
      dot-product mask, plus ``ShaderNodeAmbientOcclusion`` crevice darkening

Deutsche Blender-5.2-UI-Pfade:
    - Shader-Editor -> Principled BSDF (Grundfarbe, Metallisch, Rauheit, IOR, Schicht)
    - Texturkoordinaten (Objekt) -> Rausch-Textur -> Wertebereich zuordnen -> Bump (Relief)
    - Umgebungsverdeckung (Ambient Occlusion) & Fase (Bevel) für Schmutz & Kantenabrieb
"""

from __future__ import annotations

from typing import Sequence

import bpy


def _as_rgba(color: Sequence[float]) -> tuple[float, float, float, float]:
    vals = [float(v) for v in color]
    if len(vals) == 3:
        return (vals[0], vals[1], vals[2], 1.0)
    return (vals[0], vals[1], vals[2], vals[3])


def ensure_node_tree(mat: bpy.types.Material) -> bpy.types.NodeTree:
    """Return ``mat.node_tree`` cleanly without Blender 5.2 ``use_nodes`` warnings."""
    if mat.node_tree is None:
        mat.use_nodes = True
    return mat.node_tree


def _new_clean_material(name: str) -> tuple[bpy.types.Material, bpy.types.NodeTree, bpy.types.Node, bpy.types.Node]:
    """Create a fresh material with cleared node tree, Output, and Principled BSDF."""
    mat = bpy.data.materials.new(name=name)
    nt = ensure_node_tree(mat)
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (900, 0)

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (560, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat, nt, bsdf, out


def _add_edge_wear_mask(
    nt: bpy.types.NodeTree,
    noise_socket: bpy.types.NodeSocket,
    edge_wear_radius: float,
    x_offset: float = -120.0,
    y_offset: float = 360.0,
) -> bpy.types.NodeSocket:
    """Build a fast Cycles Edge Wear mask via Bevel vs Geometry Normal dot product.

    Returns a scalar mask socket in ``[0..1]`` where ``1.0`` highlights worn edges.
    """
    links = nt.links

    mr_rad = nt.nodes.new("ShaderNodeMapRange")
    mr_rad.location = (x_offset - 360, y_offset - 80)
    mr_rad.clamp = True
    mr_rad.inputs["From Min"].default_value = 0.2
    mr_rad.inputs["From Max"].default_value = 0.8
    mr_rad.inputs["To Min"].default_value = max(0.002, float(edge_wear_radius) * 0.4)
    mr_rad.inputs["To Max"].default_value = float(edge_wear_radius) * 1.6
    links.new(noise_socket, mr_rad.inputs["Value"])

    bevel = nt.nodes.new("ShaderNodeBevel")
    bevel.location = (x_offset - 160, y_offset - 80)
    bevel.samples = 4
    links.new(mr_rad.outputs["Result"], bevel.inputs["Radius"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    geom.location = (x_offset - 160, y_offset + 80)

    dot = nt.nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    dot.location = (x_offset + 40, y_offset)
    links.new(geom.outputs["Normal"], dot.inputs[0])
    links.new(bevel.outputs["Normal"], dot.inputs[1])

    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.use_clamp = True
    inv.location = (x_offset + 220, y_offset)
    inv.inputs[0].default_value = 1.0
    links.new(dot.outputs["Value"], inv.inputs[1])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.location = (x_offset + 400, y_offset)
    ramp.color_ramp.elements[0].position = 0.02
    ramp.color_ramp.elements[1].position = 0.16
    links.new(inv.outputs["Value"], ramp.inputs[0])

    return ramp.outputs["Color"]


def build_pbr_imperfection_material(
    name: str,
    base_color: Sequence[float] = (0.18, 0.18, 0.2, 1.0),
    metallic: float = 0.0,
    roughness_min: float = 0.22,
    roughness_max: float = 0.45,
    ior: float = 1.45,
    bump_strength: float = 0.08,
    bump_distance: float = 0.002,
    noise_scale: float = 12.0,
    detail_scale: float = 60.0,
    add_ao_dirt: bool = True,
    ao_distance: float = 0.15,
    ao_darken: float = 0.35,
    add_edge_wear: bool = False,
    edge_wear_radius: float = 0.015,
    coat_weight: float = 0.0,
    coat_roughness: float = 0.05,
) -> bpy.types.Material:
    """Build a multi-scale procedural PBR material with realistic imperfections.

    Combines macro + micro ``ShaderNodeTexNoise`` breakup (Object coordinates),
    clamped ``Map Range`` roughness variation, subtle physical ``Bump``,
    optional ``Ambient Occlusion`` crevice darkening, optional Cycles Bevel
    dot-product Edge Wear, and optional Clearcoat.
    """
    mat, nt, bsdf, _out = _new_clean_material(name)
    links = nt.links

    rgba = _as_rgba(base_color)
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Metallic"].default_value = float(metallic)
    bsdf.inputs["IOR"].default_value = float(ior)
    bsdf.inputs["Coat Weight"].default_value = float(coat_weight)
    bsdf.inputs["Coat Roughness"].default_value = float(coat_roughness)
    bsdf.inputs["Coat IOR"].default_value = 1.5

    # 1. Object coordinates -> Mapping
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-1050, 0)

    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.location = (-850, 0)
    links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])

    # 2. Multi-scale Noise (Macro FBM + Micro Multifractal replacing removed Musgrave)
    noise_macro = nt.nodes.new("ShaderNodeTexNoise")
    noise_macro.label = "Macro Breakup"
    noise_macro.location = (-580, 40)
    noise_macro.noise_type = "FBM"
    noise_macro.inputs["Scale"].default_value = float(noise_scale)
    noise_macro.inputs["Detail"].default_value = 8.0
    noise_macro.inputs["Roughness"].default_value = 0.62
    links.new(mapping.outputs["Vector"], noise_macro.inputs["Vector"])

    noise_micro = nt.nodes.new("ShaderNodeTexNoise")
    noise_micro.label = "Micro Detail"
    noise_micro.location = (-580, -240)
    noise_micro.noise_type = "MULTIFRACTAL"
    noise_micro.normalize = False
    noise_micro.inputs["Scale"].default_value = float(detail_scale)
    noise_micro.inputs["Detail"].default_value = 10.0
    noise_micro.inputs["Roughness"].default_value = 0.68
    links.new(mapping.outputs["Vector"], noise_micro.inputs["Vector"])

    # Combine macro + micro for roughness & bump
    mix_noise = nt.nodes.new("ShaderNodeMix")
    mix_noise.label = "Multi-Scale Combine"
    mix_noise.location = (-320, -100)
    mix_noise.data_type = "RGBA"
    mix_noise.blend_type = "OVERLAY"
    mix_noise.clamp_result = True
    mix_noise.inputs[0].default_value = 0.35
    links.new(noise_macro.outputs[0], mix_noise.inputs[6])
    links.new(noise_micro.outputs[0], mix_noise.inputs[7])

    # 3. Roughness Map Range
    mr_rough = nt.nodes.new("ShaderNodeMapRange")
    mr_rough.location = (-40, -100)
    mr_rough.clamp = True
    mr_rough.inputs["From Min"].default_value = 0.25
    mr_rough.inputs["From Max"].default_value = 0.75
    mr_rough.inputs["To Min"].default_value = float(roughness_min)
    mr_rough.inputs["To Max"].default_value = float(roughness_max)
    links.new(mix_noise.outputs[2], mr_rough.inputs["Value"])

    rough_socket: bpy.types.NodeSocket = mr_rough.outputs["Result"]

    # 4. Subtle physical Bump (Distance in meters!)
    if bump_strength > 0.0:
        bump = nt.nodes.new("ShaderNodeBump")
        bump.location = (240, -280)
        bump.inputs["Strength"].default_value = float(bump_strength)
        bump.inputs["Distance"].default_value = float(bump_distance)
        links.new(mix_noise.outputs[2], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # 5. Subtle Base Color micro-variation
    mix_albedo = nt.nodes.new("ShaderNodeMix")
    mix_albedo.label = "Albedo Micro-Variation"
    mix_albedo.location = (-40, 140)
    mix_albedo.data_type = "RGBA"
    mix_albedo.blend_type = "MIX"
    dark_var = (rgba[0] * 0.88, rgba[1] * 0.88, rgba[2] * 0.88, 1.0)
    light_var = (min(0.88, rgba[0] * 1.10), min(0.88, rgba[1] * 1.10), min(0.88, rgba[2] * 1.10), 1.0)
    mix_albedo.inputs[6].default_value = dark_var
    mix_albedo.inputs[7].default_value = light_var
    links.new(noise_macro.outputs[0], mix_albedo.inputs[0])

    color_socket: bpy.types.NodeSocket = mix_albedo.outputs[2]

    # 6. Optional Edge Wear (Cycles Bevel + Geometry Normal dot product)
    if add_edge_wear:
        edge_mask = _add_edge_wear_mask(nt, noise_macro.outputs[0], edge_wear_radius)

        edge_col = nt.nodes.new("ShaderNodeMix")
        edge_col.label = "Edge Wear Highlight"
        edge_col.location = (220, 200)
        edge_col.data_type = "RGBA"
        edge_col.blend_type = "MIX"
        worn_rgb = (
            min(0.85, rgba[0] * 1.35 + 0.06),
            min(0.85, rgba[1] * 1.35 + 0.06),
            min(0.85, rgba[2] * 1.35 + 0.06),
            1.0,
        )
        edge_col.inputs[7].default_value = worn_rgb
        links.new(edge_mask, edge_col.inputs[0])
        links.new(color_socket, edge_col.inputs[6])
        color_socket = edge_col.outputs[2]

        edge_rough = nt.nodes.new("ShaderNodeMix")
        edge_rough.label = "Edge Polish Roughness"
        edge_rough.location = (220, -60)
        edge_rough.data_type = "FLOAT"
        edge_rough.inputs[3].default_value = max(0.08, float(roughness_min) * 0.65)
        links.new(edge_mask, edge_rough.inputs[0])
        links.new(rough_socket, edge_rough.inputs[2])
        rough_socket = edge_rough.outputs[0]

    # 7. Optional Ambient Occlusion crevice dirt darkening
    if add_ao_dirt:
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.location = (120, 20)
        ao.samples = 16
        ao.inside = False
        ao.only_local = False
        ao.inputs["Distance"].default_value = float(ao_distance)

        mix_ao = nt.nodes.new("ShaderNodeMix")
        mix_ao.label = "AO Crevice Dirt"
        mix_ao.location = (360, 120)
        mix_ao.data_type = "RGBA"
        mix_ao.blend_type = "MULTIPLY"
        mix_ao.inputs[0].default_value = float(ao_darken)
        links.new(color_socket, mix_ao.inputs[6])
        links.new(ao.outputs["AO"], mix_ao.inputs[7])
        color_socket = mix_ao.outputs[2]

    links.new(color_socket, bsdf.inputs["Base Color"])
    links.new(rough_socket, bsdf.inputs["Roughness"])

    return mat


# ---------------------------------------------------------------------------
# Ready-to-use Studio PBR Material Presets
# ---------------------------------------------------------------------------


def create_brushed_metal(
    name: str = "Mat_Brushed_Metal",
    base_color: Sequence[float] = (0.45, 0.46, 0.48, 1.0),
    brush_stretch: Sequence[float] = (80.0, 1.0, 1.0),
    roughness_min: float = 0.16,
    roughness_max: float = 0.36,
    add_edge_wear: bool = True,
) -> bpy.types.Material:
    """Create anisotropic brushed stainless steel / aluminum with directional grain."""
    mat = build_pbr_imperfection_material(
        name=name,
        base_color=base_color,
        metallic=1.0,
        roughness_min=roughness_min,
        roughness_max=roughness_max,
        ior=1.5,
        bump_strength=0.09,
        bump_distance=0.001,
        noise_scale=14.0,
        detail_scale=45.0,
        add_ao_dirt=True,
        ao_distance=0.18,
        ao_darken=0.45,
        add_edge_wear=add_edge_wear,
        edge_wear_radius=0.015,
    )
    nt = ensure_node_tree(mat)
    tex_coord = next((n for n in nt.nodes if n.bl_idname == "ShaderNodeTexCoord"), None)
    noise_micro = next((n for n in nt.nodes if n.label == "Micro Detail"), None)
    if tex_coord is not None and noise_micro is not None:
        # Dedicated anisotropic Mapping for brush lines only so macro patina & edge wear stay isotropic
        brush_map = nt.nodes.new("ShaderNodeMapping")
        brush_map.label = "Brush Anisotropy Mapping"
        brush_map.location = (-850, -240)
        brush_map.inputs["Scale"].default_value = (
            float(brush_stretch[0]),
            float(brush_stretch[1]),
            float(brush_stretch[2]),
        )
        nt.links.new(tex_coord.outputs["Object"], brush_map.inputs["Vector"])
        nt.links.new(brush_map.outputs["Vector"], noise_micro.inputs["Vector"])
    bsdf = next((n for n in nt.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled"), None)
    if bsdf is not None:
        bsdf.inputs["Anisotropic"].default_value = 0.45
    return mat


def create_painted_metal_carpaint(
    name: str = "Mat_CarPaint",
    base_color: Sequence[float] = (0.03, 0.10, 0.30, 1.0),
    metallic: float = 0.85,
    coat_weight: float = 1.0,
    coat_roughness: float = 0.04,
    flake_scale: float = 500.0,
    add_edge_wear: bool = False,
) -> bpy.types.Material:
    """Create metallic automotive / coated housing paint with clearcoat micro-flakes."""
    mat, nt, bsdf, _out = _new_clean_material(name)
    links = nt.links

    bsdf.inputs["Base Color"].default_value = _as_rgba(base_color)
    bsdf.inputs["Metallic"].default_value = float(metallic)
    bsdf.inputs["IOR"].default_value = 1.5
    bsdf.inputs["Coat Weight"].default_value = float(coat_weight)
    bsdf.inputs["Coat IOR"].default_value = 1.5

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-860, 0)

    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.label = "Metallic Flakes"
    vor.location = (-560, 40)
    vor.inputs["Scale"].default_value = float(flake_scale)
    links.new(tex_coord.outputs["Object"], vor.inputs["Vector"])

    mr_flake = nt.nodes.new("ShaderNodeMapRange")
    mr_flake.location = (-280, 40)
    mr_flake.clamp = True
    mr_flake.inputs["To Min"].default_value = 0.24
    mr_flake.inputs["To Max"].default_value = 0.38
    links.new(vor.outputs["Distance"], mr_flake.inputs["Value"])
    links.new(mr_flake.outputs["Result"], bsdf.inputs["Roughness"])

    # Clearcoat subtle micro-swirl breakup
    swirl = nt.nodes.new("ShaderNodeTexNoise")
    swirl.label = "Clearcoat Imperfections"
    swirl.location = (-560, -240)
    swirl.inputs["Scale"].default_value = 18.0
    swirl.inputs["Detail"].default_value = 8.0
    links.new(tex_coord.outputs["Object"], swirl.inputs["Vector"])

    mr_coat = nt.nodes.new("ShaderNodeMapRange")
    mr_coat.location = (-280, -200)
    mr_coat.clamp = True
    mr_coat.inputs["From Min"].default_value = 0.3
    mr_coat.inputs["From Max"].default_value = 0.75
    mr_coat.inputs["To Min"].default_value = max(0.015, float(coat_roughness) * 0.6)
    mr_coat.inputs["To Max"].default_value = min(0.20, float(coat_roughness) * 2.2)
    links.new(swirl.outputs[0], mr_coat.inputs["Value"])
    links.new(mr_coat.outputs["Result"], bsdf.inputs["Coat Roughness"])

    coat_bump = nt.nodes.new("ShaderNodeBump")
    coat_bump.location = (180, -280)
    coat_bump.inputs["Strength"].default_value = 0.03
    coat_bump.inputs["Distance"].default_value = 0.0005
    links.new(swirl.outputs[0], coat_bump.inputs["Height"])
    links.new(coat_bump.outputs["Normal"], bsdf.inputs["Coat Normal"])

    if add_edge_wear:
        edge_mask = _add_edge_wear_mask(nt, swirl.outputs[0], 0.012)
        mix_col = nt.nodes.new("ShaderNodeMix")
        mix_col.location = (220, 180)
        mix_col.data_type = "RGBA"
        mix_col.inputs[6].default_value = _as_rgba(base_color)
        mix_col.inputs[7].default_value = (0.55, 0.56, 0.58, 1.0)
        links.new(edge_mask, mix_col.inputs[0])
        links.new(mix_col.outputs[2], bsdf.inputs["Base Color"])

    return mat


def create_matte_industrial_plastic(
    name: str = "Mat_Industrial_Plastic",
    base_color: Sequence[float] = (0.055, 0.058, 0.062, 1.0),
    roughness_min: float = 0.36,
    roughness_max: float = 0.54,
    grain_scale: float = 320.0,
    add_edge_wear: bool = True,
) -> bpy.types.Material:
    """Create realistic ABS/polycarbonate industrial plastic with micro-grain."""
    return build_pbr_imperfection_material(
        name=name,
        base_color=base_color,
        metallic=0.0,
        roughness_min=roughness_min,
        roughness_max=roughness_max,
        ior=1.48,
        bump_strength=0.07,
        bump_distance=0.001,
        noise_scale=5.0,
        detail_scale=grain_scale,
        add_ao_dirt=True,
        ao_distance=0.12,
        ao_darken=0.30,
        add_edge_wear=add_edge_wear,
        edge_wear_radius=0.01,
    )


def create_realistic_concrete(
    name: str = "Mat_Realistic_Concrete",
    base_color_dark: Sequence[float] = (0.14, 0.135, 0.125, 1.0),
    base_color_light: Sequence[float] = (0.34, 0.33, 0.31, 1.0),
    roughness_min: float = 0.52,
    roughness_max: float = 0.88,
    specular_level: float = 0.35,
    bump_distance: float = 0.012,
) -> bpy.types.Material:
    """Create multi-scale architectural concrete with pores, matte Oren-Nayar, and AO."""
    mat, nt, bsdf, _out = _new_clean_material(name)
    links = nt.links

    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["IOR"].default_value = 1.5
    bsdf.inputs["Specular IOR Level"].default_value = float(specular_level)
    bsdf.inputs["Diffuse Roughness"].default_value = 0.35

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-980, 0)

    n_macro = nt.nodes.new("ShaderNodeTexNoise")
    n_macro.location = (-700, 180)
    n_macro.noise_type = "FBM"
    n_macro.inputs["Scale"].default_value = 2.5
    n_macro.inputs["Detail"].default_value = 12.0
    n_macro.inputs["Roughness"].default_value = 0.68
    links.new(tex_coord.outputs["Object"], n_macro.inputs["Vector"])

    n_meso = nt.nodes.new("ShaderNodeTexNoise")
    n_meso.location = (-700, -80)
    n_meso.noise_type = "MULTIFRACTAL"
    n_meso.normalize = False
    n_meso.inputs["Scale"].default_value = 22.0
    n_meso.inputs["Detail"].default_value = 14.0
    n_meso.inputs["Roughness"].default_value = 0.72
    links.new(tex_coord.outputs["Object"], n_meso.inputs["Vector"])

    pores = nt.nodes.new("ShaderNodeTexVoronoi")
    pores.label = "Concrete Pores"
    pores.location = (-700, -340)
    pores.inputs["Scale"].default_value = 85.0
    pores.inputs["Randomness"].default_value = 1.0
    links.new(tex_coord.outputs["Object"], pores.inputs["Vector"])

    pore_ramp = nt.nodes.new("ShaderNodeValToRGB")
    pore_ramp.location = (-440, -340)
    pore_ramp.color_ramp.elements[0].position = 0.0
    pore_ramp.color_ramp.elements[1].position = 0.14
    links.new(pores.outputs["Distance"], pore_ramp.inputs[0])

    # Color mix + AO
    mix_tones = nt.nodes.new("ShaderNodeMix")
    mix_tones.location = (-420, 140)
    mix_tones.data_type = "RGBA"
    mix_tones.blend_type = "OVERLAY"
    mix_tones.clamp_result = True
    mix_tones.inputs[0].default_value = 0.45
    links.new(n_macro.outputs[0], mix_tones.inputs[6])
    links.new(n_meso.outputs[0], mix_tones.inputs[7])

    col_ramp = nt.nodes.new("ShaderNodeValToRGB")
    col_ramp.location = (-180, 180)
    col_ramp.color_ramp.elements[0].position = 0.22
    col_ramp.color_ramp.elements[0].color = _as_rgba(base_color_dark)
    col_ramp.color_ramp.elements[1].position = 0.78
    col_ramp.color_ramp.elements[1].color = _as_rgba(base_color_light)
    links.new(mix_tones.outputs[2], col_ramp.inputs[0])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.location = (-180, -20)
    ao.samples = 16
    ao.inputs["Distance"].default_value = 0.25

    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.location = (180, 140)
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs[0].default_value = 0.55
    links.new(col_ramp.outputs["Color"], mix_ao.inputs[6])
    links.new(ao.outputs["AO"], mix_ao.inputs[7])
    links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    # Roughness
    mr_rough = nt.nodes.new("ShaderNodeMapRange")
    mr_rough.location = (180, -60)
    mr_rough.clamp = True
    mr_rough.inputs["From Min"].default_value = 0.2
    mr_rough.inputs["From Max"].default_value = 0.8
    mr_rough.inputs["To Min"].default_value = float(roughness_min)
    mr_rough.inputs["To Max"].default_value = float(roughness_max)
    links.new(mix_tones.outputs[2], mr_rough.inputs["Value"])
    links.new(mr_rough.outputs["Result"], bsdf.inputs["Roughness"])

    # Bump combining meso grit and air pores
    mix_bump = nt.nodes.new("ShaderNodeMix")
    mix_bump.location = (-140, -300)
    mix_bump.data_type = "RGBA"
    mix_bump.blend_type = "MULTIPLY"
    mix_bump.inputs[0].default_value = 0.65
    links.new(n_meso.outputs[0], mix_bump.inputs[6])
    links.new(pore_ramp.outputs["Color"], mix_bump.inputs[7])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.location = (220, -280)
    bump.inputs["Strength"].default_value = 0.65
    bump.inputs["Distance"].default_value = float(bump_distance)
    links.new(mix_bump.outputs[2], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def create_procedural_wood(
    name: str = "Mat_Procedural_Wood",
    dark_color: Sequence[float] = (0.08, 0.035, 0.015, 1.0),
    light_color: Sequence[float] = (0.28, 0.14, 0.06, 1.0),
    grain_scale: float = 4.5,
    roughness_min: float = 0.35,
    roughness_max: float = 0.62,
    coat_weight: float = 0.25,
) -> bpy.types.Material:
    """Create procedural organic wood using pre-distorted double Wave grain."""
    mat, nt, bsdf, _out = _new_clean_material(name)
    links = nt.links

    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["IOR"].default_value = 1.5
    bsdf.inputs["Coat Weight"].default_value = float(coat_weight)
    bsdf.inputs["Coat Roughness"].default_value = 0.18

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-1040, 0)

    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.location = (-840, 0)
    mapping.inputs["Scale"].default_value = (1.0, 4.5, 1.0)
    links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])

    # Pre-distortion wave for organic fiber waviness
    wave_dist = nt.nodes.new("ShaderNodeTexWave")
    wave_dist.location = (-600, -160)
    wave_dist.wave_type = "BANDS"
    wave_dist.bands_direction = "Y"
    wave_dist.inputs["Scale"].default_value = float(grain_scale) * 2.5
    wave_dist.inputs["Distortion"].default_value = 2.5
    wave_dist.inputs["Detail"].default_value = 6.0
    links.new(mapping.outputs["Vector"], wave_dist.inputs["Vector"])

    mix_vec = nt.nodes.new("ShaderNodeMix")
    mix_vec.location = (-360, 0)
    mix_vec.data_type = "VECTOR"
    mix_vec.inputs[0].default_value = 0.08
    links.new(mapping.outputs["Vector"], mix_vec.inputs[4])  # A_Vector
    links.new(wave_dist.outputs["Color"], mix_vec.inputs[5])  # B_Vector

    wave_grain = nt.nodes.new("ShaderNodeTexWave")
    wave_grain.location = (-120, 0)
    wave_grain.wave_type = "BANDS"
    wave_grain.bands_direction = "Y"
    wave_grain.inputs["Scale"].default_value = float(grain_scale)
    wave_grain.inputs["Distortion"].default_value = 6.5
    wave_grain.inputs["Detail"].default_value = 10.0
    wave_grain.inputs["Detail Roughness"].default_value = 0.7
    links.new(mix_vec.outputs[1], wave_grain.inputs["Vector"])  # Result_Vector

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.location = (140, 140)
    ramp.color_ramp.elements[0].position = 0.15
    ramp.color_ramp.elements[0].color = _as_rgba(dark_color)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = _as_rgba(light_color)
    links.new(wave_grain.outputs[1], ramp.inputs[0])  # Factor
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    mr_rough = nt.nodes.new("ShaderNodeMapRange")
    mr_rough.location = (180, -60)
    mr_rough.clamp = True
    mr_rough.inputs["To Min"].default_value = float(roughness_min)
    mr_rough.inputs["To Max"].default_value = float(roughness_max)
    links.new(wave_grain.outputs[1], mr_rough.inputs["Value"])
    links.new(mr_rough.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.location = (220, -260)
    bump.inputs["Strength"].default_value = 0.18
    bump.inputs["Distance"].default_value = 0.003
    links.new(wave_grain.outputs[1], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def create_architectural_glass(
    name: str = "Mat_Architectural_Glass",
    tint_color: Sequence[float] = (0.96, 0.99, 0.98, 1.0),
    ior: float = 1.50,
    roughness_min: float = 0.005,
    roughness_max: float = 0.03,
    thin_wall: bool = True,
) -> bpy.types.Material:
    """Create physical architectural or solid glass using Blender 5.2 ``Thin Wall``."""
    mat, nt, bsdf, _out = _new_clean_material(name)
    links = nt.links

    bsdf.inputs["Base Color"].default_value = _as_rgba(tint_color)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["IOR"].default_value = float(ior)
    bsdf.inputs["Transmission Weight"].default_value = 1.0
    if "Thin Wall" in bsdf.inputs:
        bsdf.inputs["Thin Wall"].default_value = bool(thin_wall)

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-680, -60)

    smudge = nt.nodes.new("ShaderNodeTexNoise")
    smudge.label = "Subtle Glass Smudge"
    smudge.location = (-420, -60)
    smudge.inputs["Scale"].default_value = 4.0
    smudge.inputs["Detail"].default_value = 5.0
    links.new(tex_coord.outputs["Object"], smudge.inputs["Vector"])

    mr_rough = nt.nodes.new("ShaderNodeMapRange")
    mr_rough.location = (-120, -60)
    mr_rough.clamp = True
    mr_rough.inputs["From Min"].default_value = 0.35
    mr_rough.inputs["From Max"].default_value = 0.75
    mr_rough.inputs["To Min"].default_value = float(roughness_min)
    mr_rough.inputs["To Max"].default_value = float(roughness_max)
    links.new(smudge.outputs[0], mr_rough.inputs["Value"])
    links.new(mr_rough.outputs["Result"], bsdf.inputs["Roughness"])

    # Very subtle glass warble (Ian Hubert principle)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.location = (200, -220)
    bump.inputs["Strength"].default_value = 0.015
    bump.inputs["Distance"].default_value = 0.001
    links.new(smudge.outputs[0], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


if __name__ == "__main__":
    mats = [
        create_brushed_metal(),
        create_painted_metal_carpaint(),
        create_matte_industrial_plastic(),
        create_realistic_concrete(),
        create_procedural_wood(),
        create_architectural_glass(),
    ]
    print("Created studio PBR presets:", [m.name for m in mats])

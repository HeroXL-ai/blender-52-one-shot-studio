"""Blender 5.2 Native Compositor Film-Look Pipeline.

Implements subtle studio optical post-processing using 100% Blender 5.2 LTS
native Compositor APIs:
    - ``scene.compositing_node_group`` (replaces removed ``scene.node_tree``)
    - ``CompositorNodeTree`` + ``NodeGroupOutput`` (replaces ``CompositorNodeComposite``)
    - ``ShaderNodeMix`` with ``data_type='RGBA'`` (replaces ``CompositorNodeMixRGB``)
    - ``ShaderNodeTexNoise`` (replaces ``CompositorNodeTexture``)
    - Socket-based inputs on ``CompositorNodeGlare``, ``CompositorNodeLensdist``,
      ``CompositorNodeColorBalance``, ``CompositorNodeEllipseMask``, ``CompositorNodeBlur``.

Deutsche Blender-5.2-UI-Pfade:
    - Editor: Compositor -> Compositing-Node-Gruppe
    - Nodes: Renderebenen -> Blendung (Glare) -> Linsenverzerrung -> Farbbalance
      -> Ellipsenmaske + Weichzeichnen (Vignette) -> Rausch-Textur (Filmkorn) -> Gruppenausgabe
"""

from __future__ import annotations

from typing import Sequence

import bpy


def _as_rgba(color: Sequence[float]) -> tuple[float, float, float, float]:
    """Normalize a 3- or 4-component sequence to an RGBA float tuple."""
    vals = [float(v) for v in color]
    if len(vals) == 3:
        return (vals[0], vals[1], vals[2], 1.0)
    if len(vals) >= 4:
        return (vals[0], vals[1], vals[2], vals[3])
    raise ValueError(f"Expected 3 or 4 color components, got {len(vals)}")


def _get_or_create_compositor_tree(tree_name: str) -> bpy.types.NodeTree:
    """Return a clean CompositorNodeTree named ``tree_name`` (idempotent)."""
    existing = bpy.data.node_groups.get(tree_name)
    if existing is not None and existing.bl_idname == "CompositorNodeTree":
        ng = existing
        ng.nodes.clear()
        ng.interface.clear()
    else:
        ng = bpy.data.node_groups.new(tree_name, "CompositorNodeTree")

    ng.interface.new_socket(
        name="Image",
        in_out="OUTPUT",
        socket_type="NodeSocketColor",
    )
    return ng


def apply_compositor_filmlook(
    scene: bpy.types.Scene | None = None,
    tree_name: str = "Studio_FilmLook_Comp",
    glare_type: str = "Fog Glow",
    glare_threshold: float = 1.2,
    glare_strength: float = 0.18,
    glare_size: float = 0.65,
    lens_distortion: float = 0.008,
    lens_dispersion: float = 0.004,
    vignette_strength: float = 0.22,
    grain_strength: float = 0.015,
    color_balance_mode: str = "Lift/Gamma/Gain",
    lift: Sequence[float] = (1.0, 1.0, 1.0, 1.0),
    gamma: Sequence[float] = (1.0, 1.0, 1.0, 1.0),
    gain: Sequence[float] = (1.0, 1.0, 1.0, 1.0),
    offset: Sequence[float] = (0.0, 0.0, 0.0, 1.0),
    power: Sequence[float] = (1.0, 1.0, 1.0, 1.0),
    slope: Sequence[float] = (1.0, 1.0, 1.0, 1.0),
    add_viewer: bool = True,
    animate_grain: bool = True,
) -> bpy.types.NodeTree:
    """Build and attach a Blender 5.2 studio film-look compositor node group.

    Node order (scene-linear):
        Render Layers -> Glare -> Lens Distortion -> Color Balance (LGG)
        -> Subtle Vignette (Ellipse Mask + Gaussian Blur + Multiply)
        -> Procedural Film Grain (4D Noise + Overlay)
        -> Group Output (+ optional Viewer).

    Args:
        scene: Target scene. Defaults to ``bpy.context.scene``.
        tree_name: Name of the ``CompositorNodeTree`` datablock.
        glare_type: Blender 5.2 Glare type (``'Fog Glow'``, ``'Bloom'``, ``'Ghosts'``, ``'Streaks'``).
        glare_threshold: HDR highlight threshold (keep ``>= 1.0`` to avoid milky wash).
        glare_strength: Subtle bloom intensity (studio sweetspot ``0.10..0.30``).
        glare_size: Glow falloff size (``0.5..0.8``).
        lens_distortion: Subtle radial barrel/pincushion distortion (``-0.015..+0.015``).
        lens_dispersion: Subtle chromatic aberration (``0.003..0.012``).
        vignette_strength: Edge darkening multiply factor (``0.15..0.30``).
        grain_strength: Procedural film grain overlay factor (``0.01..0.04``).
        lift: RGBA shadows lift for ``Lift/Gamma/Gain`` color balance.
        gamma: RGBA midtones gamma for ``Lift/Gamma/Gain`` color balance.
        gain: RGBA highlights gain for ``Lift/Gamma/Gain`` color balance.
        add_viewer: Attach a ``CompositorNodeViewer`` for Image Editor inspection.
        animate_grain: Add a ``frame`` driver on 4D Noise ``W`` so grain evolves per frame.

    Returns:
        The created/updated ``CompositorNodeTree`` datablock.
    """
    scene = scene or bpy.context.scene
    scene.render.use_compositing = True

    ng = _get_or_create_compositor_tree(tree_name)
    scene.compositing_node_group = ng
    nodes = ng.nodes
    links = ng.links

    # 1. Render Layers (Renderebenen)
    rl = nodes.new("CompositorNodeRLayers")
    rl.location = (-900, 0)

    # 2. Glare / Pro-Mist Bloom (Blendung)
    glare = nodes.new("CompositorNodeGlare")
    glare.location = (-620, 0)
    glare.inputs["Type"].default_value = glare_type
    glare.inputs["Quality"].default_value = "High"
    glare.inputs["Threshold"].default_value = float(glare_threshold)
    glare.inputs["Smoothness"].default_value = 0.2
    glare.inputs["Strength"].default_value = float(glare_strength)
    glare.inputs["Size"].default_value = float(glare_size)

    # 3. Lens Distortion & Subtle Chromatic Aberration (Linsenverzerrung)
    lens = nodes.new("CompositorNodeLensdist")
    lens.location = (-360, 0)
    lens.inputs["Type"].default_value = "Radial"
    lens.inputs["Distortion"].default_value = float(lens_distortion)
    lens.inputs["Dispersion"].default_value = float(lens_dispersion)
    lens.inputs["Fit"].default_value = True

    # 4. Color Balance (Farbbalance — Lift/Gamma/Gain or ASC-CDL Offset/Power/Slope)
    # Blender 5.2 exact menu strings:
    #   'Lift/Gamma/Gain', 'Offset/Power/Slope (ASC-CDL)', 'White Point'
    # Blender 5.2 exact RGBA socket indices:
    #   Lift/Gamma/Gain:    in[4]=Color Lift, in[6]=Color Gamma, in[8]=Color Gain
    #   Offset/Power/Slope: in[10]=Color Offset, in[12]=Color Power, in[14]=Color Slope
    cb_mode_norm = (
        "Offset/Power/Slope (ASC-CDL)"
        if color_balance_mode in ("Offset/Power/Slope", "Offset/Power/Slope (ASC-CDL)", "ASC-CDL")
        else color_balance_mode
    )
    cb = nodes.new("CompositorNodeColorBalance")
    cb.location = (-100, 0)
    cb.inputs["Type"].default_value = cb_mode_norm
    cb.inputs["Factor"].default_value = 1.0
    if cb_mode_norm == "Offset/Power/Slope (ASC-CDL)":
        cb.inputs[10].default_value = _as_rgba(offset)
        cb.inputs[12].default_value = _as_rgba(power)
        cb.inputs[14].default_value = _as_rgba(slope)
    else:
        cb.inputs[4].default_value = _as_rgba(lift)
        cb.inputs[6].default_value = _as_rgba(gamma)
        cb.inputs[8].default_value = _as_rgba(gain)

    # 5. Subtle Vignette (Ellipsenmaske + Gaußscher Weichzeichner + Multiplizieren)
    ell = nodes.new("CompositorNodeEllipseMask")
    ell.location = (-360, -340)
    ell.inputs["Position"].default_value = (0.5, 0.5)
    ell.inputs["Size"].default_value = (0.86, 0.86)

    # Scale blur radius gently to current resolution so 320x180 and 1920x1080 both look soft
    blur_px = max(32.0, min(scene.render.resolution_x, scene.render.resolution_y) * 0.30)
    blur = nodes.new("CompositorNodeBlur")
    blur.location = (-100, -340)
    blur.inputs["Type"].default_value = "Gaussian"
    blur.inputs["Size"].default_value = (blur_px, blur_px)

    vig_mix = nodes.new("ShaderNodeMix")
    vig_mix.name = "Vignette_Multiply"
    vig_mix.label = "Vignette Multiply"
    vig_mix.location = (220, 0)
    vig_mix.data_type = "RGBA"
    vig_mix.blend_type = "MULTIPLY"
    vig_mix.clamp_factor = True
    vig_mix.inputs[0].default_value = float(vignette_strength)

    # 6. Procedural Film Grain (4D Rausch-Textur + Ineinanderkopieren)
    noise = nodes.new("ShaderNodeTexNoise")
    noise.name = "FilmGrain_Noise"
    noise.label = "Film Grain 4D Noise"
    noise.location = (220, -340)
    noise.noise_dimensions = "4D"
    noise.inputs["Scale"].default_value = 450.0
    noise.inputs["Detail"].default_value = 2.0
    noise.inputs["Roughness"].default_value = 0.5
    if animate_grain:
        w_driver = noise.inputs["W"].driver_add("default_value")
        w_driver.driver.expression = "frame"

    grain_mix = nodes.new("ShaderNodeMix")
    grain_mix.name = "FilmGrain_Overlay"
    grain_mix.label = "Film Grain Overlay"
    grain_mix.location = (500, 0)
    grain_mix.data_type = "RGBA"
    grain_mix.blend_type = "OVERLAY"
    grain_mix.clamp_factor = True
    grain_mix.inputs[0].default_value = float(grain_strength)

    # 7. Group Output (Gruppenausgabe) + optional Viewer
    out = nodes.new("NodeGroupOutput")
    out.location = (800, 0)

    # Wire node graph (ShaderNodeMix RGBA: in[6]=A_Color, in[7]=B_Color, out[2]=Result_Color)
    links.new(rl.outputs["Image"], glare.inputs["Image"])
    links.new(glare.outputs["Image"], lens.inputs["Image"])
    links.new(lens.outputs["Image"], cb.inputs["Image"])

    links.new(ell.outputs["Mask"], blur.inputs["Image"])
    links.new(cb.outputs["Image"], vig_mix.inputs[6])
    links.new(blur.outputs["Image"], vig_mix.inputs[7])

    links.new(vig_mix.outputs[2], grain_mix.inputs[6])
    links.new(noise.outputs[0], grain_mix.inputs[7])  # Factor -> B_Color
    links.new(grain_mix.outputs[2], out.inputs[0])

    if add_viewer:
        viewer = nodes.new("CompositorNodeViewer")
        viewer.location = (800, -220)
        links.new(grain_mix.outputs[2], viewer.inputs["Image"])

    return ng


if __name__ == "__main__":
    tree = apply_compositor_filmlook()
    print(f"Compositor node group ready: {tree.name} ({len(tree.nodes)} nodes, {len(tree.links)} links)")

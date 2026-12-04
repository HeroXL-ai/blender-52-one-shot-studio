"""Production-ready Blender 5.2.3 LTS Python (``bpy``) Studio Template Library.

Implements the studio defaults from Playbooks 01..05 using 100% native
Blender 5.2 LTS APIs (zero deprecated ``use_nodes``, ``scene.node_tree``,
``CompositorNodeComposite``, ``CompositorNodeMixRGB``, ``ShaderNodeTexMusgrave``,
``use_auto_smooth``, or removed ``action.fcurves``).
"""

from __future__ import annotations

import bpy

from .camera_cinematic_rig import (
    add_subtle_camera_shake,
    animate_camera_move,
    create_cinematic_camera_rig,
    get_action_fcurves,
)
from .geometry_quality_helper import (
    add_studio_backdrop_cyc,
    add_subtle_warble,
    prepare_studio_mesh,
)
from .lighting_studio_and_volumetrics import (
    clear_default_world_gray,
    create_gobo_spotlight,
    create_studio_three_point_rig,
    create_volumetric_fog_domain,
    setup_hdri_separated,
)
from .material_imperfections_helper import (
    build_pbr_imperfection_material,
    create_architectural_glass,
    create_brushed_metal,
    create_matte_industrial_plastic,
    create_painted_metal_carpaint,
    create_procedural_wood,
    create_realistic_concrete,
    ensure_node_tree,
)
from .setup_compositor_filmlook import apply_compositor_filmlook
from .setup_cycles_cinematic import (
    CYCLES_PRESETS,
    apply_cycles_cinematic,
    configure_output_format,
)

BLENDER_MIN_VERSION: tuple[int, int, int] = (5, 2, 0)


def check_blender_version(min_version: tuple[int, int, int] = BLENDER_MIN_VERSION) -> tuple[int, int, int]:
    """Verify the running Blender version meets ``min_version`` (default 5.2.0)."""
    current = tuple(int(v) for v in bpy.app.version[:3])
    if current < min_version:
        raise RuntimeError(
            f"bpy_templates requires Blender {min_version[0]}.{min_version[1]}.{min_version[2]}+, "
            f"but running Blender {bpy.app.version_string}"
        )
    return current


__all__ = [
    "BLENDER_MIN_VERSION",
    "CYCLES_PRESETS",
    "check_blender_version",
    # 01: Cycles & Output
    "apply_cycles_cinematic",
    "configure_output_format",
    # 01/04: Compositor Film Look
    "apply_compositor_filmlook",
    # 02: Lighting, World & Volumetrics
    "clear_default_world_gray",
    "setup_hdri_separated",
    "create_studio_three_point_rig",
    "create_gobo_spotlight",
    "create_volumetric_fog_domain",
    # 03: Materials & Imperfections
    "ensure_node_tree",
    "build_pbr_imperfection_material",
    "create_brushed_metal",
    "create_painted_metal_carpaint",
    "create_matte_industrial_plastic",
    "create_realistic_concrete",
    "create_procedural_wood",
    "create_architectural_glass",
    # 04: Camera Rig & Slotted Actions
    "get_action_fcurves",
    "create_cinematic_camera_rig",
    "animate_camera_move",
    "add_subtle_camera_shake",
    # 05: Geometry Quality
    "prepare_studio_mesh",
    "add_studio_backdrop_cyc",
    "add_subtle_warble",
]

"""Example: EDIT mode — Modify an existing scene.

Demonstrates the edit workflow: load existing .blend, modify objects,
add new objects, adjust materials, save.

Usage:
    BLENDER_PATH=/path/to/blender python .claude/skills/blender_full/helpers/execute_blender_edit.py \
        .claude/skills/blender_full/examples/edit_scene.py \
        /path/to/existing.blend \
        outputs/test_edit
"""

import bpy
import math

# Load existing scene (BLEND_FILE_PATH is auto-injected by executor)
bpy.ops.wm.open_mainfile(filepath=BLEND_FILE_PATH)

# === EDITS ===

# 1. Move an existing object (use exact name from inspect_blend.py output)
try:
    table = bpy.data.objects["TableTop"]
    table.location.x += 0.5  # Shift right
except KeyError:
    print("[INFO] TableTop not found, skipping move")

# 2. Change material color on an existing object
try:
    obj = bpy.data.objects["Leg_1"]
    if obj.data.materials:
        mat = obj.data.materials[0]
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = (0.8, 0.6, 0.2, 1.0)  # Gold
            bsdf.inputs["Metallic"].default_value = 0.9
except KeyError:
    print("[INFO] Leg_1 not found, skipping material change")

# 3. Add a new object to the scene
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15, location=(0.5, 0, 0.55))
vase = bpy.context.active_object
vase.name = "Vase"

vase_mat = bpy.data.materials.new(name="VaseMat")
vase_mat.use_nodes = True
bsdf = vase_mat.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = (0.1, 0.4, 0.6, 1.0)
bsdf.inputs["Roughness"].default_value = 0.3
vase.data.materials.append(vase_mat)

# Add subdivision for smooth surface
mod = vase.modifiers.new(name="Subsurf", type='SUBSURF')
mod.levels = 2

# 4. Adjust lighting if present
for obj in bpy.data.objects:
    if obj.type == 'LIGHT':
        obj.data.energy *= 1.2  # Brighten by 20%
        break

# === END EDITS ===

# Save modified scene (OUTPUT_BLEND_PATH is auto-injected)
bpy.ops.wm.save_as_mainfile(filepath=OUTPUT_BLEND_PATH)
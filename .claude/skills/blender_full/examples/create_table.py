"""Example: CREATE mode — A modern coffee table from scratch.

Demonstrates the standard create workflow: clear scene, add primitives,
apply materials, add modifiers, save.

Usage:
    BLENDER_PATH=/path/to/blender python .claude/skills/blender_full/helpers/execute_blender.py \
        .claude/skills/blender_full/examples/create_table.py \
        outputs/test_create
"""

import bpy
import math

# 1. Clear scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# 2. Table top — flat cube
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.45))
top = bpy.context.active_object
top.name = "TableTop"
top.scale = (1.2, 0.6, 0.03)

# Glass material
glass_mat = bpy.data.materials.new(name="GlassMat")
glass_mat.use_nodes = True
bsdf = glass_mat.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = (0.9, 0.95, 1.0, 1.0)
bsdf.inputs["Transmission"].default_value = 0.8
bsdf.inputs["Roughness"].default_value = 0.05
bsdf.inputs["IOR"].default_value = 1.45
top.data.materials.append(glass_mat)

# 3. Metal legs
leg_mat = bpy.data.materials.new(name="MetalLegMat")
leg_mat.use_nodes = True
bsdf = leg_mat.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = (0.15, 0.15, 0.15, 1.0)
bsdf.inputs["Metallic"].default_value = 0.95
bsdf.inputs["Roughness"].default_value = 0.2

leg_positions = [(-1.0, -0.45, 0.225), (1.0, -0.45, 0.225),
                 (-1.0, 0.45, 0.225), (1.0, 0.45, 0.225)]

for i, pos in enumerate(leg_positions):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.025, depth=0.45, location=pos)
    leg = bpy.context.active_object
    leg.name = f"Leg_{i+1}"
    leg.data.materials.append(leg_mat)

# 4. Cross support
bpy.ops.mesh.primitive_cylinder_add(radius=0.015, depth=2.0, location=(0, 0, 0.1))
cross = bpy.context.active_object
cross.name = "CrossSupport"
cross.rotation_euler = (0, math.radians(90), 0)
cross.data.materials.append(leg_mat)

# 5. Save
bpy.ops.wm.save_as_mainfile(filepath=OUTPUT_BLEND_PATH)
import bpy
import math

# 1. Clear scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# 2. Materials
# Wood Material
wood_mat = bpy.data.materials.new(name="Wood")
wood_mat.use_nodes = True
wood_nodes = wood_mat.node_tree.nodes
bsdf_wood = wood_nodes.get("Principled BSDF")
bsdf_wood.inputs["Base Color"].default_value = (0.2, 0.1, 0.05, 1.0)  # Dark brown
bsdf_wood.inputs["Roughness"].default_value = 0.4

# Metal Material
metal_mat = bpy.data.materials.new(name="Metal")
metal_mat.use_nodes = True
metal_nodes = metal_mat.node_tree.nodes
bsdf_metal = metal_nodes.get("Principled BSDF")
bsdf_metal.inputs["Base Color"].default_value = (0.02, 0.02, 0.02, 1.0)  # Black
bsdf_metal.inputs["Metallic"].default_value = 0.9
bsdf_metal.inputs["Roughness"].default_value = 0.2

# 3. Tabletop
# Dimensions: 1.2m x 0.6m x 0.05m (Blender cube size=2.0, so scale accordingly)
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.425))
tabletop = bpy.context.active_object
tabletop.name = "Tabletop"
tabletop.scale = (1.2, 0.6, 0.05)
tabletop.data.materials.append(wood_mat)

# Add Bevel
bevel_mod = tabletop.modifiers.new(name="Bevel", type='BEVEL')
bevel_mod.width = 0.005
bevel_mod.segments = 3

# 4. Legs
leg_positions = [
    (0.55, 0.25, 0.2),
    (0.55, -0.25, 0.2),
    (-0.55, 0.25, 0.2),
    (-0.55, -0.25, 0.2)
]

for i, pos in enumerate(leg_positions):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=pos)
    leg = bpy.context.active_object
    leg.name = f"Leg_{i}"
    leg.scale = (0.03, 0.03, 0.4)
    leg.data.materials.append(metal_mat)

# 5. Save (OUTPUT_BLEND_PATH is injected by execute_blender.py)
# bpy.ops.wm.save_as_mainfile(filepath=OUTPUT_BLEND_PATH)

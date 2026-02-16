import bpy
import math

# 1. Clear scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# 2. Materials
# Wood Material with Noise
wood_mat = bpy.data.materials.new(name="Wood")
wood_mat.use_nodes = True
nodes = wood_mat.node_tree.nodes
links = wood_mat.node_tree.links
bsdf = nodes.get("Principled BSDF")

# Noise for Grain
noise = nodes.new(type='ShaderNodeTexNoise')
noise.inputs['Scale'].default_value = 20.0
noise.inputs['Detail'].default_value = 15.0
ramp = nodes.new(type='ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color = (0.2, 0.1, 0.05, 1.0)
ramp.color_ramp.elements[1].color = (0.25, 0.12, 0.06, 1.0)

links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
bsdf.inputs["Roughness"].default_value = 0.4

# Glass Material for lower shelf
glass_mat = bpy.data.materials.new(name="Glass")
glass_mat.use_nodes = True
nodes_glass = glass_mat.node_tree.nodes
bsdf_glass = nodes_glass.get("Principled BSDF")
bsdf_glass.inputs["Base Color"].default_value = (0.9, 0.9, 1.0, 1.0)
bsdf_glass.inputs["Metallic"].default_value = 0.0
bsdf_glass.inputs["Roughness"].default_value = 0.05
bsdf_glass.inputs["Transmission Weight"].default_value = 1.0 # Eevee/Cycles support
bsdf_glass.inputs["IOR"].default_value = 1.45

# Metal Material
metal_mat = bpy.data.materials.new(name="Metal")
metal_mat.use_nodes = True
metal_nodes = metal_mat.node_tree.nodes
bsdf_metal = metal_nodes.get("Principled BSDF")
bsdf_metal.inputs["Base Color"].default_value = (0.02, 0.02, 0.02, 1.0)  # Black
bsdf_metal.inputs["Metallic"].default_value = 0.9
bsdf_metal.inputs["Roughness"].default_value = 0.2

# 3. Tabletop
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.425))
tabletop = bpy.context.active_object
tabletop.name = "Tabletop"
tabletop.scale = (1.2, 0.6, 0.05)
tabletop.data.materials.append(wood_mat)

# Add Bevel
bevel_mod = tabletop.modifiers.new(name="Bevel", type='BEVEL')
bevel_mod.width = 0.005
bevel_mod.segments = 3

# 4. Lower Glass Shelf
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.2))
shelf = bpy.context.active_object
shelf.name = "LowerShelf"
shelf.scale = (1.05, 0.45, 0.01) # Slightly smaller than the top
shelf.data.materials.append(glass_mat)

# 5. Legs
leg_positions = [
    (0.55, 0.25, 0.2125),
    (0.55, -0.25, 0.2125),
    (-0.55, 0.25, 0.2125),
    (-0.55, -0.25, 0.2125)
]

for i, pos in enumerate(leg_positions):
    # Cylinder legs for modern look
    bpy.ops.mesh.primitive_cylinder_add(radius=0.015, depth=0.425, location=pos)
    leg = bpy.context.active_object
    leg.name = f"Leg_{i}"
    leg.data.materials.append(metal_mat)

# 5. Save (OUTPUT_BLEND_PATH is injected by execute_blender.py)
# bpy.ops.wm.save_as_mainfile(filepath=OUTPUT_BLEND_PATH)

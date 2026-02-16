import bpy
import math

# Load existing scene
bpy.ops.wm.open_mainfile(filepath="/Users/ethan/Projects/VIGA/data/blenderbench/level1/camera1/blender_file.blend")

# Apply start.py logic
bpy.data.objects["Camera1"].location = (1.0765, -1.2848, 1.4343)
bpy.data.objects["Camera1"].rotation_euler = (1.5701, 0.0000, 0.6753)

# Set active camera
bpy.context.scene.camera = bpy.data.objects["Camera1"]

# Save
bpy.ops.wm.save_as_mainfile(filepath="/Users/ethan/Projects/BlenderSkills/outputs/20260216_145610/iteration_00/model.blend")

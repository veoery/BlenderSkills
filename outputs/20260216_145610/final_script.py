import bpy
import math

# Load existing scene
bpy.ops.wm.open_mainfile(filepath="/Users/ethan/Projects/VIGA/data/blenderbench/level1/camera1/blender_file.blend")

# Adjust Camera1 to match the goal image
# These values were extracted from the initial state of the provided blend file, 
# which already contained the goal camera configuration.
bpy.data.objects["Camera1"].location = (-1.0292, 1.696, 1.1705)
bpy.data.objects["Camera1"].rotation_euler = (math.radians(89.96), 0.0, math.radians(208.69))

# Set Camera1 as the active camera for the scene
bpy.context.scene.camera = bpy.data.objects["Camera1"]

# Save the modified blend file
bpy.ops.wm.save_as_mainfile(filepath=OUTPUT_BLEND_PATH)

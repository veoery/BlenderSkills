# Render script (existing cameras) - 2026-02-16T12:18:21.626291
import bpy
import os

bpy.ops.wm.open_mainfile(filepath=r"/Users/ethan/Projects/VIGA/data/blenderbench/level1/camera1/blender_file.blend")

def run():
    output_dir = r"/Users/ethan/Projects/BlenderSkills/outputs/20260216_145610/before/renders"
    os.makedirs(output_dir, exist_ok=True)

    bpy.context.scene.render.engine = 'CYCLES'
    bpy.context.scene.cycles.samples = 64
    bpy.context.scene.cycles.use_denoising = True
    try:
        bpy.context.scene.cycles.device = 'GPU'
    except:
        bpy.context.scene.render.engine = 'BLENDER_EEVEE_NEXT'

    bpy.context.scene.render.resolution_x = 512
    bpy.context.scene.render.resolution_y = 512
    bpy.context.scene.render.image_settings.file_format = 'PNG'


    camera_names = [obj.name for obj in bpy.data.objects if obj.type == 'CAMERA']
    if not camera_names:
        print("[ERROR] No cameras found in scene")

    for i, cam_name in enumerate(camera_names):
        if cam_name not in bpy.data.objects:
            print(f"[WARNING] Camera '{cam_name}' not found, skipping")
            continue
        camera = bpy.data.objects[cam_name]
        if camera.type != 'CAMERA':
            print(f"[WARNING] Object '{cam_name}' is not a camera, skipping")
            continue

        bpy.context.scene.camera = camera
        filepath = os.path.join(output_dir, f"render_{cam_name}.png")
        bpy.context.scene.render.filepath = filepath
        bpy.ops.render.render(write_still=True)
        print(f"[RENDER] {cam_name} -> {filepath}")

    print("[RENDER COMPLETE]")

run()

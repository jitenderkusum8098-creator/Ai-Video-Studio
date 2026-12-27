import bpy, math, os
from mathutils import Vector
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x = 480
sc.render.resolution_y = 480
sc.render.resolution_percentage = 100
sc.render.fps = 25
sc.frame_end = 50
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.render.film_transparent = True
cu = bpy.data.curves.new("Extruded title", "FONT")
# Noto Sans Devanagari is installed in the container for Hindi titles.
font_path = "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf"
if os.path.exists(font_path):
    cu.font = bpy.data.fonts.load(font_path)
cu.body = os.environ.get("JX_TITLE", "JX STUDIO")
cu.align_x = "CENTER"
cu.align_y = "CENTER"
cu.extrude = 0.12
cu.bevel_depth = 0.025
cu.bevel_resolution = 3
ob = bpy.data.objects.new("3D Title", cu)
sc.collection.objects.link(ob)
mat = bpy.data.materials.new("Metallic Gold")
mat.diffuse_color = (0.83, 0.58, 0.18, 1)
mat.use_nodes = True
bs = mat.node_tree.nodes.get("Principled BSDF")
bs.inputs["Base Color"].default_value = (0.83, 0.53, 0.12, 1)
bs.inputs["Metallic"].default_value = 0.72
bs.inputs["Roughness"].default_value = 0.24
ob.data.materials.append(mat)
bpy.context.view_layer.update()
w = max(ob.dimensions.x, 1.0)
h = max(ob.dimensions.y, 0.5)
camd = bpy.data.cameras.new("Camera")
cam = bpy.data.objects.new("Camera", camd)
sc.collection.objects.link(cam)
cam.location = (0, 0, 12)
camd.type = "ORTHO"
camd.ortho_scale = max(w * 1.35, h * 2.0, 4.0)
sc.camera = cam
for name, loc, power, size in [("Key", (-3, 4, 7), 1100, 5), ("Fill", (4, 1, 5), 650, 4)]:
    ld = bpy.data.lights.new(name, "AREA")
    lo = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(lo)
    lo.location = loc
    ld.energy = power
    ld.shape = "DISK"
    ld.size = size
    lo.rotation_euler = (Vector((0, 0, 0)) - lo.location).to_track_quat("-Z", "Y").to_euler()
ob.rotation_euler = (math.radians(18), math.radians(-24), math.radians(-12))
ob.keyframe_insert(data_path="rotation_euler", frame=1)
ob.rotation_euler = (0, 0, 0)
ob.keyframe_insert(data_path="rotation_euler", frame=50)
ob.location.z = -0.1
ob.keyframe_insert(data_path="location", frame=1)
ob.location.z = 0.15
ob.keyframe_insert(data_path="location", frame=50)
frames = os.environ["JX_FRAMES"]
os.makedirs(frames, exist_ok=True)
for f in range(1, 51):
    sc.frame_set(f)
    sc.render.filepath = os.path.join(frames, "frame_%04d.png" % f)
    bpy.ops.render.render(write_still=True)

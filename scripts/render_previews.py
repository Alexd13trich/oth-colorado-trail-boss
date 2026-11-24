"""
Render 4 clean verification PNGs of the 2026 Chevy Colorado Trail Boss:
  1. previews/01_front34.png
  2. previews/02_rear34.png
  3. previews/03_side_profile.png
  4. previews/04_wireframe_anchors.png (with upgrade anchor gizmos highlighted)
"""
import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
blend_path = os.path.abspath(argv[0])
out_dir = os.path.abspath(argv[1])
os.makedirs(out_dir, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=blend_path)
scene = bpy.context.scene

# Add clean studio lighting + ground shadow catcher / backdrop
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.light = 'STUDIO'
scene.display.shading.studio_light = 'outdoor.sl' if hasattr(scene.display.shading, 'studio_light') else ''
scene.display.shading.color_type = 'MATERIAL'
scene.display.shading.show_cavity = True
scene.display.shading.cavity_type = 'BOTH'
scene.display.shading.show_shadows = False
scene.display.shading.show_backface_culling = True
scene.render.resolution_x = 1280
scene.render.resolution_y = 760
scene.render.image_settings.file_format = 'PNG'

# Subtle neutral studio world background
if not scene.world:
    scene.world = bpy.data.worlds.new('World')
scene.world.color = (0.18, 0.20, 0.23)

cam_data = bpy.data.cameras.new('PreviewCam')
cam_data.lens = 50.0
cam_obj = bpy.data.objects.new('PreviewCam', cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj


def shoot(filename, az_deg, el_deg, dist=8.2, target=(0.0, 0.05, 0.92), ortho=False, ortho_scale=6.2):
    az, el = math.radians(az_deg), math.radians(el_deg)
    # Front is Blender -Y, Left is +X, Right is -X
    fwd = Vector((0.0, -1.0, 0.0))
    right = Vector((-1.0, 0.0, 0.0))
    dirv = (fwd * math.cos(az) + right * math.sin(az)) * math.cos(el) + Vector((0.0, 0.0, math.sin(el)))
    tgt = Vector(target)
    cam_obj.data.type = 'ORTHO' if ortho else 'PERSP'
    if ortho:
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.lens = 50.0
    cam_obj.location = tgt + dirv * dist
    cam_obj.rotation_euler = (tgt - cam_obj.location).to_track_quat('-Z', 'Y').to_euler()
    out_path = os.path.join(out_dir, filename)
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print(f'[preview] rendered {out_path}')


# 1. Front 3/4 view (low hero angle matching user's reference photo!)
shoot('01_front34.png', az_deg=34, el_deg=8, dist=6.8, target=(0.0, -0.30, 0.88))

# 2. Rear 3/4 view (showing 5'2" bed, embossed tailgate, vertical tail lights, corner-step bumper)
shoot('02_rear34.png', az_deg=142, el_deg=17, dist=7.8, target=(0.0, 0.25, 0.94))

# 3. Clean Orthographic Side Profile (showing crew cab, short box, lifted stance, wheel arch clearance)
shoot('03_side_profile.png', az_deg=-90, el_deg=0, dist=10.0, target=(0.0, 0.08, 0.96), ortho=True, ortho_scale=6.1)

# 4. Wireframe + Upgrade Anchor Markers view
# Add bright colored spheres at all key upgrade anchor positions (Blender space: X=-Ux, Y=-Uz, Z=Uy)
ANCHOR_MARKERS_BLENDER = {
    'cosm_Winch':        ( 0.000, -2.555, 0.560),
    'cosm_Front_Bumper': ( 0.000, -2.495, 0.585),
    'cosm_Front':        ( 0.000, -2.505, 0.740),
    'cosm_Hood':         ( 0.000, -1.720, 1.400),
    'cosm_Roof_Bar':     ( 0.000, -0.100, 1.792),
    'cosm_Roof':         ( 0.000,  0.250, 1.832),
    'cosm_Bed':          ( 0.000,  1.770, 0.870),
    'cosm_Side_Left':    ( 0.935,  1.800, 1.295),
    'cosm_Side_Right':   (-0.935,  1.800, 1.295),
    'cosm_Snorkel':      ( 0.905, -0.865, 1.195),  # Driver A-pillar (Blender +X = Unity -X)
    'cosm_Side_Step':    ( 0.000, -0.050, 0.380),
    'cosm_Rear_Bumper':  ( 0.000,  2.652, 0.640),
    'cosm_WhipLights':   ( 0.000,  2.585, 1.315),
}

mat_anchor = bpy.data.materials.new('mat_anchor_gizmo')
mat_anchor.diffuse_color = (1.0, 0.25, 0.05, 1.0)
mat_wire = bpy.data.materials.new('mat_wire_overlay')
mat_wire.diffuse_color = (0.15, 0.85, 1.0, 1.0)

# Turn on wireframe display on all mesh objects by adding a thin Wireframe modifier copy or Workbench wire
for o in list(scene.objects):
    if o.type == 'MESH':
        wcopy = o.copy()
        wcopy.data = o.data.copy()
        wcopy.name = o.name + '_wire'
        scene.collection.objects.link(wcopy)
        wcopy.data.materials.clear()
        wcopy.data.materials.append(mat_wire)
        mod = wcopy.modifiers.new('Wire', 'WIREFRAME')
        mod.thickness = 0.0035
        mod.use_replace = True
        mod.offset = 0.002

for nm, pos in ANCHOR_MARKERS_BLENDER.items():
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.055)
    me = bpy.data.meshes.new(nm)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat_anchor)
    ao = bpy.data.objects.new(nm, me)
    ao.location = pos
    scene.collection.objects.link(ao)

shoot('04_wireframe_anchors.png', az_deg=42, el_deg=22, dist=8.0, target=(0.0, 0.0, 0.96))
print('[preview] all 4 renders complete')

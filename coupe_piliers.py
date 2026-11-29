# -*- coding: utf-8 -*-
"""Coupe longitudinale suivant l'axe des poteaux P1->P6 — révélation des réseaux RIZ."""
import bpy, os, math
from mathutils import Vector

BASE = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
SRC  = os.path.join(BASE, "maquette_S2_RIZ_26112026.blend")
OUT  = os.path.join(BASE, "maquette_S2_coupe_piliers.blend")
REND = os.path.join(BASE, "rendu_RIZ_V53", "coupe_longitudinale_P1_P6.png")

bpy.ops.wm.open_mainfile(filepath=SRC)
scene = bpy.context.scene

# Axe des poteaux principaux (monde Blender) : P1 (0.3,4.0) -> P6 (-1.6,61.8)
A = Vector((0.3, 4.0, 0.0)); B = Vector((-1.6, 61.8, 0.0))
dirv = (B - A).normalized()
perp = Vector((-dirv.y, dirv.x, 0.0))            # normal au plan de coupe
mid = (A + B) / 2.0
angle = math.degrees(math.atan2(dirv.y, dirv.x)) - 90.0  # rotation du cube (X local = normal)

# 1. Plan de coupe visuel (fin, bleu) — trace l'axe de la coupe au sol
cut_col = bpy.data.collections.get("09_Coupe_Longitudinale_P1_P6")
if not cut_col:
    cut_col = bpy.data.collections.new("09_Coupe_Longitudinale_P1_P6")
    scene.collection.children.link(cut_col)

def mat(n, rgba, alpha=1.0):
    m=bpy.data.materials.get(n) or bpy.data.materials.new(n); m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    if bs:
        bs.inputs["Base Color"].default_value=rgba
        if "Alpha" in bs.inputs: bs.inputs["Alpha"].default_value=alpha
    if hasattr(m,'surface_render_method') and alpha<1.0: m.surface_render_method='BLENDED'
    return m

M_CUT = mat("Mat_Plan_Coupe", (0.10,0.35,0.75,1))

# 2. Volume de découpe : retire tout ce qui est du côté caméra du plan
bpy.ops.mesh.primitive_cube_add(size=1)
cutter = bpy.context.object
cutter.name = "VOLUME_COUPE"
cutter.scale = (240.0, 240.0, 240.0)
cutter.location = mid + perp * (-120.0)
cutter.rotation_euler = (0, 0, math.radians(angle))
for c in list(cutter.users_collection): c.objects.unlink(cutter)
cut_col.objects.link(cutter)

# 3. Appliquer la découpe au terrain et aux chaussées (côté caméra supprimé)
targets = ["MNT_SONATRACH_RIZ_262pts", "Highway_2x2_SO", "Highway_2x2_NE"]
n = 0
for name in targets:
    ob = bpy.data.objects.get(name)
    if not ob or ob.type != 'MESH': continue
    mod = ob.modifiers.new(name="COUPE_P1_P6", type='BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.object = cutter
    try:
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.modifier_apply(modifier=mod.name)
        n += 1
    except Exception as e:
        print("Boolean ignore sur", name, e)
print("Maillages coupes:", n)

# 4. Tracé du plan de coupe au sol (ligne bleue le long de l'axe)
cu = bpy.data.curves.new("Axe_Coupe_P1_P6", 'CURVE'); cu.dimensions='3D'
cu.bevel_depth = 0.12; cu.bevel_resolution = 2
sp = cu.splines.new('POLY'); sp.points.add(1)
for i,p in enumerate((A,B)):
    sp.points[i].co = (p.x, p.y, 1.2, 1.0)
ob = bpy.data.objects.new("Axe_Coupe_P1_P6", cu); cut_col.objects.link(ob)
ob.data.materials.append(M_CUT)

# 5. Caméra de section : vue orthographique perpendiculaire au plan, côté réseaux
cam_data = bpy.data.cameras.new("Cam_Coupe_P1_P6")
cam = bpy.data.objects.new("Cam_Coupe_P1_P6", cam_data)
scene.collection.objects.link(cam)
cam.location = mid + perp * (-150.0) + Vector((0,0,6.0))
target = mid + Vector((0,0,1.0))
cam.rotation_euler = (target - cam.location).to_track_quat('-Z','Y').to_euler()
cam_data.type = 'ORTHO'
cam_data.ortho_scale = 88.0
scene.camera = cam

# 6. Rendu
scene.render.engine = 'CYCLES'
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.render.resolution_x = 1700
scene.render.resolution_y = 850
scene.render.filepath = REND
bpy.ops.render.render(write_still=True)

bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("COUPE TERMINEE:", OUT)

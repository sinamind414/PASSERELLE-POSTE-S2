# -*- coding: utf-8 -*-
"""
Correction du levé topo dans la maquette Blender.
Remplace le sol simplifié par les vraies données du DXF topographique :
 - 9 courbes de niveau (Z 20/25/30/35/40) + étiquettes
 - 24 axes/contours de routes (Z réels)
 - 1 axe de voie ferrée (Z réels)
La passerelle (P1-P15) et les réseaux sont conservés.
"""
import bpy
import json
import os
import math
import sys
from mathutils import Vector

SKIP_RENDER = "--no-render" in sys.argv

BASE = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
BLEND_IN = os.path.join(BASE, "maquette_passerelle_s2.blend")
BLEND_OUT = os.path.join(BASE, "maquette_passerelle_s2_topo.blend")
RENDER_DIR = os.path.join(BASE, "renders")
os.makedirs(RENDER_DIR, exist_ok=True)

CENTER = Vector((110.0, 62.0, 25.0))  # centrage appliqué à la maquette d'origine

topo = json.load(open(os.path.join(BASE, "topo_polylines.json"), encoding="utf-8"))
topo_ent = json.load(open(os.path.join(BASE, "topo_entities.json"), encoding="utf-8"))

bpy.ops.wm.open_mainfile(filepath=BLEND_IN)
scene = bpy.context.scene
col = bpy.data.collections.get("PASSERELLE_S2") or scene.collection

# ---------------------------------------------------------------------------
# 1. SUPPRESSION DE L'ANCIEN SOL SIMPLIFIÉ
# ---------------------------------------------------------------------------
PREFIXES = ("Sol_general", "Plateau_NE", "Chaussee_2x2", "Marquage_",
            "Ballast_voie_ferree", "Rail_", "Zone_grutage_")
EXACT = {"LBL_G3 (sur 2x2)", "LBL_Sol 2x2 +22,40", "LBL_Plateau NE +28,00"}
removed = []
for ob in list(scene.objects):
    if any(ob.name.startswith(p) for p in PREFIXES) or ob.name in EXACT:
        removed.append(ob.name)
        bpy.data.objects.remove(ob, do_unlink=True)
print("Objets sol supprimés (%d): %s" % (len(removed), ", ".join(removed[:12])))

# ---------------------------------------------------------------------------
# 2. MATÉRIAUX TOPO
# ---------------------------------------------------------------------------
def mat(name, rgba, rough=0.8):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = rgba
    b.inputs["Roughness"].default_value = rough
    return m

CONTOUR_COLORS = {
    20.0: mat("Niveau 20", (0.20, 0.45, 0.85, 1)),
    25.0: mat("Niveau 25", (0.15, 0.65, 0.45, 1)),
    30.0: mat("Niveau 30", (0.85, 0.75, 0.15, 1)),
    35.0: mat("Niveau 35", (0.90, 0.45, 0.10, 1)),
    40.0: mat("Niveau 40", (0.80, 0.12, 0.12, 1)),
}
M_ROUTE = mat("Route (topo réel)", (0.18, 0.18, 0.19, 1))
M_RAIL = mat("Voie ferrée (topo réel)", (0.35, 0.30, 0.25, 1))
M_LBL = mat("Cote topo", (0.02, 0.02, 0.02, 1))
M_SOL = mat("Sol base topo", (0.62, 0.60, 0.52, 1))


def couche(ob):
    return col


def polyline(name, pts, radius, material):
    """Tube suivant une polylignes de points (x,y,z) déjà centrés."""
    if len(pts) < 2:
        return None
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (p[0], p[1], p[2], 1.0)
    cu.bevel_depth = radius
    cu.bevel_resolution = 2
    cu.resolution_u = 1
    ob = bpy.data.objects.new(name, cu)
    col.objects.link(ob)
    ob.data.materials.append(material)
    return ob


def centered(pts):
    return [(p[0] - CENTER.x, p[1] - CENTER.y, p[2] - CENTER.z) for p in pts]


def nearest_level(z):
    return min(CONTOUR_COLORS, key=lambda k: abs(k - z))


# ---------------------------------------------------------------------------
# 3. SOL DE BASE (plan à l'altitude minimale du levé)
# ---------------------------------------------------------------------------
zmin = min(p[2] for pl in topo["TPX_RELIEF_COURBES_NIVEAU"] for p in pl["pts"])
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, zmin - CENTER.z - 0.4))
sol = bpy.context.object
sol.name = "Sol_base_topo_reel"
sol.scale = (560, 400, 1)
sol.data.materials.append(M_SOL)
for c in list(sol.users_collection):
    c.objects.unlink(sol)
col.objects.link(sol)

# ---------------------------------------------------------------------------
# 4. COURBES DE NIVEAU (vrai levé topo, Z réels) + étiquettes
# ---------------------------------------------------------------------------
n = 0
for pl in topo["TPX_RELIEF_COURBES_NIVEAU"]:
    z = sum(p[2] for p in pl["pts"]) / len(pl["pts"])
    lvl = nearest_level(z)
    polyline("Courbe_%02d_%s" % (n, str(int(lvl))), centered(pl["pts"]), 0.16, CONTOUR_COLORS[lvl])
    n += 1
print("Courbes de niveau ajoutées:", n)

for e in topo_ent["entities"]:
    if e["layer"] == "TPX_RELIEF_COURBES_NIVEAU_TEXTE" and e["text"] and e["pts"]:
        x, y, z = e["pts"][0]
        bpy.ops.object.text_add(location=(x - CENTER.x, y - CENTER.y, z - CENTER.z + 0.5))
        t = bpy.context.object
        t.name = "Cote_" + str(e["text"])
        t.data.body = e["text"]
        t.data.size = 3.0
        t.data.align_x = 'CENTER'
        t.data.materials.append(M_LBL)
        for c in list(t.users_collection):
            c.objects.unlink(t)
        col.objects.link(t)

# ---------------------------------------------------------------------------
# 5. ROUTES (axes + contours, Z réels du levé)
# ---------------------------------------------------------------------------
for key, radius in (("TPX_ROUTES_CONTOURS", 0.22), ("TPX_ROUTES_AXES", 0.12)):
    for i, pl in enumerate(topo[key]):
        polyline("%s_%02d" % (key, i), centered(pl["pts"]), radius, M_ROUTE)

# ---------------------------------------------------------------------------
# 6. VOIE FERRÉE (axe réel, Z réels)
# ---------------------------------------------------------------------------
for i, pl in enumerate(topo["TPX_VOIES_FERREES_AXES"]):
    polyline("Voie_ferree_reelle_%02d" % i, centered(pl["pts"]), 0.20, M_RAIL)

# ---------------------------------------------------------------------------
# 7. CAMÉRA DEDICATED TOPO + RENDUS
# ---------------------------------------------------------------------------
def camera(name, loc, look, lens=45, ortho=False, scale=430):
    cd = bpy.data.cameras.new(name)
    ob = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if ortho:
        cd.type = 'ORTHO'; cd.ortho_scale = scale
    else:
        cd.lens = lens
    return ob

cam_topo = camera("Cam_Topo_corrige", (300, -190, 235), (95, 55, 5), lens=42)
cam_34 = scene.objects.get("Cam_3-4")
cam_plan = scene.objects.get("Cam_Plan")
cam_ramp = scene.objects.get("Cam_Rampe")

scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'Standard'

shots = [
    (cam_topo, "maquette_topo_corrigee.png"),
    (cam_34, "maquette_vue_3-4.png"),
    (cam_plan, "maquette_plan.png"),
    (cam_ramp, "maquette_rampe.png"),
]
for cam, fname in shots:
    if cam is None or SKIP_RENDER:
        continue
    scene.camera = cam
    scene.render.filepath = os.path.join(RENDER_DIR, fname)
    bpy.ops.render.render(write_still=True)

scene.camera = cam_topo
bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
print("=" * 60)
print("MAQUETTE AVEC VRAI TOPO ENREGISTREE:", BLEND_OUT)
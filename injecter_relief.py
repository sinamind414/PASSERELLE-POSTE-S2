# -*- coding: utf-8 -*-
"""Injection du relief réel 2,5 m dans la maquette finale + rendu de contrôle."""
import bpy, os
BASE = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
DEST = os.path.join(BASE, "maquette_S2_finale.blend")
SRC = os.path.join(BASE, "relief_reel_S2.blend")
OUT = os.path.join(BASE, "maquette_S2_revue.blend")
REND = os.path.join(BASE, "renders_relief", "maquette_revue.png")
os.makedirs(os.path.dirname(REND), exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=DEST)
scene = bpy.context.scene

# 1. masquer les anciens terrains approximatifs (éviter Z-fighting)
old = ["09_Topo_Reel_DXF", "12_MNT_PyVista_GLB", "13_Topographie_Simplifiee_OBJ",
       "Sol_base_topo_reel", "Sol_base", "Courbe_niveau_reel"]
hidden = 0
for c in bpy.data.collections:
    if any(c.name.startswith(p) for p in old):
        c.hide_viewport = True
        c.hide_render = True
        hidden += 1
print("Collections terrain anciennes masquees:", hidden)

# 2. append des collections du relief réel
want = ["01_MNT_Relief_Reel_2m5", "02_Voiries_et_Rail_Reels",
        "03_Bati_Existant_S2_et_Stade", "04_Reperes_Topographiques_PT"]
with bpy.data.libraries.load(SRC, link=False) as (src, dst):
    dst.collections = [c for c in src.collections if c in want]
for col in dst.collections:
    col.name = "14_" + col.name
    scene.collection.children.link(col)
    print("Collection ajoutee:", col.name, len(col.objects), "objets")

# 3. rendu de contrôle avec la caméra officielle
cam = scene.objects.get("Cam_01_Aerienne_Globale") or scene.objects.get("Cam_Projet")
if cam:
    scene.camera = cam
scene.render.engine = 'CYCLES'
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.render.resolution_x = 1600
scene.render.resolution_y = 900
scene.render.filepath = REND
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("TERMINE:", OUT)
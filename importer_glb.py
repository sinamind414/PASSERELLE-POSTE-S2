# -*- coding: utf-8 -*-
"""Import du GLB PyVista (MNT + passerelle -24 deg + convoi) dans la maquette."""
import bpy, os
BASE = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
SRC = os.path.join(BASE, "maquette_S2_corrigee.blend")
GLB = os.path.join(BASE, "scene_passerelle_MNT_S2.glb")
OUT = os.path.join(BASE, "maquette_S2_finale.blend")

bpy.ops.wm.open_mainfile(filepath=SRC)
avant = set(o.name for o in bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=GLB)
cible = bpy.data.collections.get("12_MNT_PyVista_GLB")
if not cible:
    cible = bpy.data.collections.new("12_MNT_PyVista_GLB")
    bpy.context.scene.collection.children.link(cible)
n = 0
for o in bpy.data.objects:
    if o.name not in avant:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        cible.objects.link(o)
        n += 1
print("Objets GLB importes:", n)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("Sauvegarde:", OUT)
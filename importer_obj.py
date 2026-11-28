# -*- coding: utf-8 -*-
"""Import de Fichier3D.obj (topographie simplifiée) dans la maquette finale."""
import bpy, os
BASE = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
BLEND = os.path.join(BASE, "maquette_S2_finale.blend")
OBJ = r"C:\Users\zakaria\Desktop\Fichier3D.obj"

bpy.ops.wm.open_mainfile(filepath=BLEND)
avant = set(o.name for o in bpy.data.objects)
bpy.ops.wm.obj_import(filepath=OBJ)

col = bpy.data.collections.get("13_Topographie_Simplifiee_OBJ")
if not col:
    col = bpy.data.collections.new("13_Topographie_Simplifiee_OBJ")
    bpy.context.scene.collection.children.link(col)
n = 0
for o in bpy.data.objects:
    if o.name not in avant:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
        n += 1
print("Objets OBJ importes:", n, [o.name for o in col.objects])
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
print("Sauvegarde:", BLEND)
# -*- coding: utf-8 -*-
"""Inspection du DXF topographique (binaire) via l'importeur Blender."""
import bpy
import os
from mathutils import Vector

DXF = r"C:\Users\zakaria\Desktop\topoexport_3D_modeling.dxf"

# Activer l'importeur DXF
try:
    bpy.ops.preferences.addon_enable(module="io_scene_dxf")
except Exception as e:
    print("WARN addon_enable:", e)

bpy.ops.wm.read_factory_settings(use_empty=True)

try:
    bpy.ops.import_scene.dxf(filepath=DXF)
except Exception as e:
    print("IMPORT ERROR:", e)
    raise

objs = list(bpy.context.scene.objects)
print("NB OBJETS =", len(objs))

# BBox globale
mn = Vector((1e18, 1e18, 1e18))
mx = Vector((-1e18, -1e18, -1e18))
layer_stats = {}
for ob in objs:
    if ob.type not in {'MESH', 'CURVE', 'FONT', 'SURFACE'}:
        continue
    # bbox monde
    for c in ob.bound_box:
        w = ob.matrix_world @ Vector(c)
        for i in range(3):
            mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
    # couche = collection d'appartenance (hors scène)
    cols = [c.name for c in ob.users_collection]
    lname = cols[0] if cols else "(scene)"
    st = layer_stats.setdefault(lname, [0, Vector((1e18,)*3), Vector((-1e18,)*3)])
    st[0] += 1
    for c in ob.bound_box:
        w = ob.matrix_world @ Vector(c)
        for i in range(3):
            st[1][i] = min(st[1][i], w[i]); st[2][i] = max(st[2][i], w[i])

print("BBOX GLOBALE min=(%.3f, %.3f, %.3f) max=(%.3f, %.3f, %.3f)" % (mn.x, mn.y, mn.z, mx.x, mx.y, mx.z))
print("DIMENSIONS = (%.3f, %.3f, %.3f)" % (mx.x-mn.x, mx.y-mn.y, mx.z-mn.z))
print("=" * 70)
print("COUCHES (collection) : compte | bbox min | bbox max")
for name in sorted(layer_stats):
    cnt, bmn, bmx = layer_stats[name]
    print("%-45s %5d | (%.2f,%.2f,%.2f) | (%.2f,%.2f,%.2f)" % (
        name[:45], cnt, bmn.x, bmn.y, bmn.z, bmx.x, bmx.y, bmx.z))

print("=" * 70)
print("ECHANTILLON NOMS OBJETS (30):")
for ob in objs[:30]:
    print("  ", ob.type, "|", ob.name)

# Sauvegarde d'un blend d'inspection
bpy.ops.wm.save_as_mainfile(filepath=r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2\_topo_import.blend")
print("OK import saved")
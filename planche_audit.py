# -*- coding: utf-8 -*-
"""Planche d'audit 1:1 — 26 semelles ENCC sur le levé RIZ 26/11 (vue plan orthographique)."""
import bpy, json, os, math
from mathutils import Vector

B = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
SRC = os.path.join(B, "maquette_S2_finale_ENCC_26semelles_v2.blend")
OUT = os.path.join(B, "maquette_S2_audit_26semelles.blend")
REND = os.path.join(B, "rendu_final_ENCC", "planche_audit_26semelles.png")

bpy.ops.wm.open_mainfile(filepath=SRC)
scene = bpy.context.scene

# 1. Caméra plan orthographique centrée sur l'emprise des semelles
cam_data = bpy.data.cameras.new("Cam_Planche_Audit")
cam = bpy.data.objects.new("Cam_Planche_Audit", cam_data)
scene.collection.objects.link(cam)
cam.location = (24.0, 50.0, 260.0)
cam.rotation_euler = (0.0, 0.0, 0.0)
cam_data.type = 'ORTHO'
cam_data.ortho_scale = 135.0
scene.camera = cam

# 2. Rendu plan
scene.render.engine = 'CYCLES'
scene.cycles.samples = 40
scene.cycles.use_denoising = True
scene.render.resolution_x = 1800
scene.render.resolution_y = 1200
scene.render.filepath = REND
bpy.ops.render.render(write_still=True)

# 3. Sauvegarde
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("PLANCHE AUDIT TERMINEE:", OUT)
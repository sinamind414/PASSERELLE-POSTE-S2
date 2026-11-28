# -*- coding: utf-8 -*-
"""Recalage du stade avec les coordonnees Google Maps (2 points de controle)."""
import bpy, math, os
BASE = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
BLEND = os.path.join(BASE, "maquette_projet_reel.blend")

# --- Georeference ---
LAT0, LON0 = 35.8060458, -0.2617112      # Poste de controle S2
LATS, LONS = 35.8077301, -0.2619534      # Stade de sonatrach
DX0, DY0 = 81.83, 27.14                  # P1 / poste dans le DXF
M_PER_DEG_LAT = 111320.0
M_PER_DEG_LON = 111320.0 * math.cos(math.radians(LAT0))
dN = (LATS - LAT0) * M_PER_DEG_LAT
dE = (LONS - LON0) * M_PER_DEG_LON
SX = DX0 + dE
SY = DY0 + dN
SZ = 20.2
print("Ecart stade/poste: N=%.2f m  E=%.2f m" % (dN, dE))
print("Stade DXF: X=%.2f Y=%.2f Z=%.2f" % (SX, SY, SZ))

bpy.ops.wm.open_mainfile(filepath=BLEND)
scene = bpy.context.scene
col = bpy.data.collections.get("PROJET_REEL_S2") or scene.collection

def mat(n, rgba):
    m=bpy.data.materials.new(n); m.use_nodes=True
    b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=rgba
    return m
M_PEL=mat("Stade pelouse",(.16,.40,.18,1)); M_LIG=mat("Lignes terrain",(.92,.92,.88,1))

def box(n,c,s,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c)
    o=bpy.context.object; o.name=n; o.scale=s; o.data.materials.append(m)
    for k in list(o.users_collection): k.objects.unlink(o)
    col.objects.link(o); return o

for o in list(scene.objects):
    if o.name.startswith("Stade_") or o.name=="LBL_STADE":
        bpy.data.objects.remove(o,do_unlink=True)

box("Stade_pelouse",(SX,SY,SZ),(100,60,.35),M_PEL)
for yy in (SY-30,SY+30): box("Stade_ligne_bord",(SX,yy,SZ+.22),(100,.35,.05),M_LIG)
box("Stade_ligne_milieu",(SX,SY,SZ+.22),(.35,60,.05),M_LIG)
for xx in (SX-50,SX+50): box("Stade_ligne_but",(xx,SY,SZ+.22),(.35,16,.05),M_LIG)
box("Stade_panneau",(SX,SY,SZ+1.5),(.1,.1,.1),M_LIG)
bpy.ops.object.text_add(location=(SX,SY-38,SZ+2.0))
t=bpy.context.object; t.name="LBL_STADE"; t.data.body="STADE SONATRACH 35.80773,-0.26195"
t.data.size=3.2; t.data.align_x='CENTER'; t.data.materials.append(M_LIG)
for k in list(t.users_collection): k.objects.unlink(t)
col.objects.link(t)

cam=scene.objects.get("Cam_Projet")
if cam: scene.camera=cam
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
print("TERMINE")
# -*- coding: utf-8 -*-
"""Enrichissement du .blend à partir des 2 plans d'analyse (réseaux, grutage, semelles)."""
import bpy, json, os, math
from mathutils import Vector
BASE = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
BLEND = os.path.join(BASE, "maquette_projet_reel.blend")
pas = json.load(open(os.path.join(BASE, "passerelle_entities.json"), encoding="utf-8"))

bpy.ops.wm.open_mainfile(filepath=BLEND)
scene = bpy.context.scene
col = bpy.data.collections.get("PROJET_REEL_S2") or scene.collection

def mat(n, rgba, metal=0, rough=.6):
    m=bpy.data.materials.new(n); m.use_nodes=True
    b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=rgba
    b.inputs["Metallic"].default_value=metal
    b.inputs["Roughness"].default_value=rough
    return m

# palette conforme au plan de masse technique
M_NET = {
 "HY-_42P-BRUT_SPM":            mat("42\" Brut",(.85,.06,.06,1)),
 "PROJET_REHABILITATION_RGG3":  mat("Gaz RGG3",(1.0,.55,.05,1)),
 "E_60_202_KV_GRTE_PROJET":     mat("HTA 60/220 kV GRTE",(.95,.30,.55,1)),
 "EAU_-_UDE_RIZ":               mat("Eau UDE RIZ",(.05,.45,.95,1)),
 "E_CABLE_ELECTRIQUE_30_KV":    mat("HTA 30 kV",(.55,.10,.75,1)),
 "CABLES_ELECTRIQUES_BASE_TE":  mat("Câbles BT TPC",(.35,.05,.45,1)),
 "EAU-DRE":                     mat("Eau DRE",(.05,.75,.75,1)),
 "FIBRE_OPTIQUE":               mat("Fibre optique",(.10,.70,.20,1)),
 "BUSE_ASSINISSEMENT":          mat("Assainissement",(.10,.20,.45,1)),
 "RÉSEAU_ANTI-INCENDIE":        mat("Réseau incendie",(.85,.10,.30,1)),
 "EAU-_2P_ALIMENTATION_S2":     mat("Eau 2\" S2",(.30,.80,.95,1)),
 "E_CABLE_ELECTRIQUE_PROJET":   mat("Câble électrique projet",(.45,.25,.65,1)),
}
M_GRUE = mat("Zone grutage",(1.0,.55,.10,1))
M_OK   = mat("Semelle libre",(.10,.65,.25,1))
M_SERV = mat("Semelle servitude",(1.0,.55,.05,1))
M_COL  = mat("Semelle collision",(.85,.05,.05,1))
M_JUS  = mat("Semelle a justifier",(.95,.85,.10,1))
M_TXT  = mat("Annotation analyse",(.02,.02,.02,1))

def tube(n,pts,r,m):
    if len(pts)<2: return
    cu=bpy.data.curves.new(n,'CURVE'); cu.dimensions='3D'
    sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for i,p in enumerate(pts): sp.points[i].co=(p[0],p[1],22.85,1)
    cu.bevel_depth=r; cu.bevel_resolution=2; cu.resolution_u=1
    o=bpy.data.objects.new(n,cu); col.objects.link(o); o.data.materials.append(m)

def box(n,c,s,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c)
    o=bpy.context.object; o.name=n; o.scale=s; o.data.materials.append(m)
    for k in list(o.users_collection): k.objects.unlink(o)
    col.objects.link(o); return o

def label(t,loc,size=2.2,m=None):
    bpy.ops.object.text_add(location=loc)
    o=bpy.context.object; o.name="LBL_A_"+str(t)[:14]; o.data.body=str(t)
    o.data.size=size; o.data.align_x='CENTER'; o.data.materials.append(m or M_TXT)
    for k in list(o.users_collection): k.objects.unlink(o)
    col.objects.link(o); return o

# ------------------------------------------------ 1. 12 RESEAUX REELS
print("=== RESEAUX ===")
for layer, mm in M_NET.items():
    es=[e for e in pas['entities'] if layer in e['layer'] and e['pts'] and len(e['pts'])>=2]
    cnt=0
    for e in es:
        pts=[(p[0],p[1]) for p in e['pts']]
        # filtre les valeurs aberrantes eventuelles
        if max(abs(p[0]) for p in pts)>1000: continue
        tube("Reseau_%s_%02d"%(layer[:18],cnt),pts,.16,mm); cnt+=1
    if cnt: print("  %-40s %d tracon(s)"%(layer[:40],cnt))

# --------------------------------------------- 2. ZONES DE GRUTAGE G1-G6
# positions lues sur le plan de masse technique (non cotees au DXF -> indicatives)
GRUES=[("G1",67,35,32.1),("G2",100,35,33.8),("G3",69,69,16.9),
       ("G4",67,99,31.2),("G5",104,99,30.0),("G6",145,121,56.6)]
for name,x,y,r in GRUES:
    bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=r,depth=.12,location=(x,y,23.0))
    o=bpy.context.object; o.name="Zone_grutage_"+name; o.data.materials.append(M_GRUE)
    for k in list(o.users_collection): k.objects.unlink(o)
    col.objects.link(o)
    label(name+" R≈%.1fm"%r,(x,y,25.0),2.6,M_GRUE)
print("Zones G1-G6 ajoutees")

# ---------------------------------------------- 3. SEMELLES / CONFLITS
SUP=[("P1",81.83,27.14,27.3,"serv"),("P2",81.83,36.24,25.1,"serv"),
     ("P3",81.50,48.30,23.0,"jus"),("P4",81.50,60.77,22.4,"ok"),
     ("P5",81.50,74.73,22.65,"col"),("P6",81.50,84.94,22.75,"col"),
     ("P7",86.63,89.90,22,"col"),("P8",100.61,89.52,22,"col"),
     ("P9",112.61,89.22,22,"col"),("P10",124.60,88.93,22,"col"),
     ("P11",136.59,88.50,22,"col"),("P12",143.39,93.10,22,"col"),
     ("P13",138.70,98.60,22,"col"),("P14",129.02,99.28,22,"col"),
     ("P15",117.32,100.28,22,"col")]
M_ST={"ok":M_OK,"serv":M_SERV,"col":M_COL,"jus":M_JUS}
for n,x,y,z,st in SUP:
    box("Semelle_"+n,(x,y,z-.3),(3.0,3.0,.6),M_ST[st])
    label(n,(x,y-2.5,z+1.2),2.0,M_ST[st])
print("15 semelles ajoutees (11 collisions / 2 servitudes / 1 a justifier / 1 libre)")

# ----------------------------------------------------- 4. ANNOTATIONS
label("COUPE A-A : TRAVEE 38,77 m — TIRANT D'AIR 4,4/4,6 m (14 m requis)",
      (81.5,52,39),2.4)
label("COUPE B-B : RAMPE EN U P7->P15 — 9/9 SEMELLES EN COLLISION",
      (116,94,36),2.4)
label("12 RESEAUX / Z = 0,000 (DXF NON COTE) — NON GEOREFERENCE (rotation +21,25 deg)",
      (110,130,34),2.3)
label("VERDICT : NON IMPLANTABLE EN L'ETAT",(110,150,34),3.0,M_COL)

cam=scene.objects.get("Cam_Projet")
if cam: scene.camera=cam
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
print("TERMINE")
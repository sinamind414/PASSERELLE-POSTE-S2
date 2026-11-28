# -*- coding: utf-8 -*-
"""Fusion : maquette officielle S2 + topo réel / stade / réseaux DXF exacts."""
import bpy, json, os
from mathutils import Vector

BASE = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
SRC  = os.path.join(BASE, "maquette_officielle_S2.blend")
OUT  = os.path.join(BASE, "maquette_S2_fusionnee.blend")
topo = json.load(open(os.path.join(BASE, "topo_polylines.json"), encoding="utf-8"))
topo_ent = json.load(open(os.path.join(BASE, "topo_entities.json"), encoding="utf-8"))
pas = json.load(open(os.path.join(BASE, "passerelle_entities.json"), encoding="utf-8"))

bpy.ops.wm.open_mainfile(filepath=SRC)
scene = bpy.context.scene

# meme origine que le script officiel
OX, OY, OZ = 81.5, 67.5, 22.0
def P(x, y, z): return (x - OX, y - OY, z - OZ)

def mkcol(n):
    c=bpy.data.collections.new(n); scene.collection.children.link(c); return c
def mat(n,rgba,rough=.7):
    m=bpy.data.materials.new(n); m.use_nodes=True
    b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=rgba
    b.inputs["Roughness"].default_value=rough; return m

C_TOPO=mkcol("09_Topo_Reel_DXF")
C_AME=mkcol("10_Amenagement_Reel")
C_RES=mkcol("11_Reseaux_DXF_Exact")

M_C={20:(.22,.45,.85,1),25:(.15,.65,.45,1),30:(.88,.78,.18,1),
     35:(.92,.45,.10,1),40:(.80,.12,.12,1)}
MC={k:mat("Niveau_%d"%k,v) for k,v in M_C.items()}
M_ROUTE=mat("Voirie_reelle",(.16,.16,.17,1))
M_RAIL=mat("Voie_ferree_reelle",(.45,.40,.35,1))
M_ARBRE=mat("Arbres_DXF",(.12,.42,.16,1))
M_PEL=mat("Stade_pelouse",(.16,.40,.18,1))
M_LIG=mat("Lignes_stade",(.92,.92,.88,1))
M_NET={
 "HY-_42P-BRUT_SPM":(.85,.06,.06,1), "PROJET_REHABILITATION_RGG3":(1,.55,.05,1),
 "E_60_202_KV_GRTE":(.95,.30,.55,1), "EAU_-_UDE_RIZ":(.05,.45,.95,1),
 "E_CABLE_ELECTRIQUE_30_KV":(.55,.10,.75,1), "CABLES_ELECTRIQUES_BASE_TE":(.35,.05,.45,1),
 "EAU-DRE":(.05,.75,.75,1), "FIBRE_OPTIQUE":(.10,.70,.20,1),
 "BUSE_ASSINISSEMENT":(.10,.20,.45,1), "RESEAU_ANTI-INCENDIE":(.85,.10,.30,1),
 "EAU-_2P_ALIMENTATION_S2":(.30,.80,.95,1), "E_CABLE_ELECTRIQUE_PROJET":(.45,.25,.65,1)}
MN={k:mat("DXF_"+k[:20],v) for k,v in M_NET.items()}

def tube(name,pts,r,m,col,zfixed=None):
    if len(pts)<2: return
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'
    sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for i,p in enumerate(pts):
        v=P(p[0],p[1], zfixed if zfixed is not None else p[2])
        sp.points[i].co=(v[0],v[1],v[2],1)
    cu.bevel_depth=r; cu.bevel_resolution=2; cu.resolution_u=1
    o=bpy.data.objects.new(name,cu); col.objects.link(o); o.data.materials.append(m)

def box(name,c,s,m,col):
    bpy.ops.mesh.primitive_cube_add(size=1,location=P(*c))
    o=bpy.context.object; o.name=name; o.scale=s; o.data.materials.append(m)
    for k in list(o.users_collection): k.objects.unlink(o)
    col.objects.link(o); return o

# ---------- 09 TOPO REEL ----------
for i,pl in enumerate(topo["TPX_RELIEF_COURBES_NIVEAU"]):
    z=sum(p[2] for p in pl["pts"])/len(pl["pts"])
    lvl=min(MC,key=lambda k:abs(k-z))
    tube("Courbe_niveau_reel_%02d"%i,pl["pts"],.18,MC[lvl],C_TOPO)
for i,pl in enumerate(topo["TPX_ROUTES_CONTOURS"]):
    tube("Voirie_reelle_%02d"%i,pl["pts"],.22,M_ROUTE,C_TOPO)
for i,pl in enumerate(topo["TPX_VOIES_FERREES_AXES"]):
    tube("Voie_ferree_reelle_%02d"%i,pl["pts"],.20,M_RAIL,C_TOPO)
nt=0
for e in topo_ent["entities"]:
    if e["layer"]=="TPX_VEGETATION_ARBRES_INDIVIDUELS" and e["pts"]:
        x,y,z=e["pts"][0]
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=5,radius=1.5,location=P(x,y,z+2))
        o=bpy.context.object; o.name="Arbre_DXF_%02d"%nt; o.data.materials.append(M_ARBRE)
        for k in list(o.users_collection): k.objects.unlink(o)
        C_TOPO.objects.link(o); nt+=1
print("Topo: courbes/routes/voie/",nt,"arbres")

# ---------- 10 STADE GEOREFERENCE ----------
SX,SY,SZ=59.96,214.64,20.2
box("Stade_SONATRACH",(SX,SY,SZ),(100,60,.35),M_PEL,C_AME)
for yy in (SY-30,SY+30): box("Stade_bord",(SX,yy,SZ+.22),(100,.35,.05),M_LIG,C_AME)
box("Stade_milieu",(SX,SY,SZ+.22),(.35,60,.05),M_LIG,C_AME)
for xx in (SX-50,SX+50): box("Stade_but",(xx,SY,SZ+.22),(.35,16,.05),M_LIG,C_AME)
print("Stade georeference ajoute")

# ---------- 11 RESEAUX DXF EXACTS ----------
cnt=0
for key,mm in MN.items():
    es=[e for e in pas['entities'] if key in e['layer'] and len(e.get('pts') or [])>=2]
    for e in es:
        pts=[(p[0],p[1]) for p in e['pts']]
        if max(abs(p[0]) for p in pts)>1000: continue
        tube("Reseau_DXF_%s_%02d"%(key[:16],cnt),pts,.16,mm,C_RES,zfixed=22.0)
        cnt+=1
print("Reseaux DXF exacts:",cnt)

scene.camera = scene.objects.get("Cam_01_Aerienne_Globale") or scene.camera
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("FUSION TERMINEE:",OUT)